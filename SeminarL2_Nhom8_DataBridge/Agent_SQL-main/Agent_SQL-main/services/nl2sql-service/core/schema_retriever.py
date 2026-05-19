"""Schema Retriever — Performs dynamic schema linking and context-based value profiling."""

import logging
import re

logger = logging.getLogger(__name__)

# Synonym dictionary to map common Vietnamese and English keywords to corresponding tables
SYNONYMS = {
    "user": ["users"],
    "khách hàng": ["users"],
    "customer": ["users"],
    "người dùng": ["users"],
    "tên": ["users", "products"],
    
    "product": ["products"],
    "sản phẩm": ["products"],
    "hàng": ["products"],
    "giá": ["products", "order_items"],
    "price": ["products", "order_items"],
    "stock": ["products"],
    "kho": ["products"],
    "danh mục": ["products"],
    "category": ["products"],
    
    "order": ["orders", "order_items"],
    "đơn hàng": ["orders", "order_items"],
    "doanh thu": ["orders", "order_items"],
    "tiền": ["orders", "order_items"],
    "trạng thái": ["orders"],
    "status": ["orders"],
    "chi": ["orders", "order_items"],
    
    "item": ["order_items"],
    "chi tiết": ["order_items"],
    "quantity": ["order_items"],
    "số lượng": ["order_items", "products"],
}


class SchemaRetriever:
    """Ranks and filters schema tables dynamically according to user question context."""

    @staticmethod
    def retrieve_schema(schema_text: str, user_query: str, top_k: int = 3) -> str:
        """Parse schema, rank tables by keyword relevance, and reconstruct pruned schema."""
        if not schema_text or not schema_text.strip():
            return schema_text

        logger.info(f"[SchemaRetriever] Dynamic schema linking for: '{user_query}'")

        # 1. Normalize query
        query_words = set(re.findall(r"\w+", user_query.lower()))
        
        # Expand query words with synonyms
        expanded_keywords = set(query_words)
        for term, tables in SYNONYMS.items():
            if term in user_query.lower():
                expanded_keywords.update(tables)
                expanded_keywords.add(term)

        # 2. Parse the schema text
        # Split by table blocks
        table_blocks = {}
        relationships_block = ""
        value_profiles = {}  # table_name -> list of blocks

        # Standard split on Markdown headers
        sections = schema_text.split("### Table: ")
        
        # The first section is usually the general header
        header = sections[0].strip()
        
        for section in sections[1:]:
            lines = section.splitlines()
            if not lines:
                continue
            table_name = lines[0].strip().split()[0]  # First word is table name
            
            # Reconstruct the block
            block_content = "### Table: " + section
            
            # Separate helper sections (like Relationships or Status Values) appended at the end of the last table block
            if "### Relationships" in block_content:
                parts = block_content.split("### Relationships")
                block_content = parts[0]
                relationships_block = "### Relationships" + parts[1]
                
            table_blocks[table_name] = block_content

        # Look for custom helper metadata blocks in the header or at the end
        extra_sections = schema_text.split("### ")
        for sec in extra_sections[1:]:
            sec_lower = sec.lower()
            if "status values for" in sec_lower:
                # E.g. "Status Values for orders.status" -> links to "orders"
                match = re.search(r"for\s+(\w+)\.", sec_lower)
                linked_table = match.group(1) if match else "orders"
                value_profiles.setdefault(linked_table, []).append("### " + sec)
            elif "categories" in sec_lower or "product categories" in sec_lower:
                value_profiles.setdefault("products", []).append("### " + sec)

        # 3. Calculate scores for each table
        scores = {}
        for table_name, block in table_blocks.items():
            score = 0
            block_lower = block.lower()
            
            # Check for direct table name matches
            if table_name.lower() in query_words:
                score += 10
                
            # Count keyword and expanded synonym matches in the table block
            for keyword in expanded_keywords:
                # Give more weight if it matches column definitions
                if re.search(rf"\b{keyword}\b", table_name.lower()):
                    score += 5
                if re.search(rf"\b{keyword}\b", block_lower):
                    score += 2

            scores[table_name] = score

        # 4. Sort and select top K tables
        sorted_tables = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        selected_tables = [t[0] for t in sorted_tables[:top_k]]
        
        # Edge case: If no score, default to users and products to avoid empty schemas
        if not selected_tables or scores[selected_tables[0]] == 0:
            selected_tables = list(table_blocks.keys())[:top_k]

        logger.info(f"[SchemaRetriever] Selected tables: {selected_tables} (from scores: {scores})")

        # 5. Reconstruct Pruned Schema
        pruned_schema_lines = []
        if header and not header.startswith("### Table:"):
            # Check if there is general introductory text
            pruned_schema_lines.append(header)
        else:
            pruned_schema_lines.append("## Database Schema (Pruned dynamic context)")

        # Add chosen tables
        for table in selected_tables:
            if table in table_blocks:
                pruned_schema_lines.append(table_blocks[table].strip())
                # Dynamic Value Profiling injection: add value profile rules for this table if they exist
                if table in value_profiles:
                    for vp_block in value_profiles[table]:
                        pruned_schema_lines.append(vp_block.strip())

        # Add relationships that connect the selected tables
        if relationships_block:
            pruned_relationships = []
            rel_lines = relationships_block.splitlines()
            pruned_relationships.append(rel_lines[0])  # "### Relationships"
            
            for line in rel_lines[1:]:
                # Only keep relationships where both tables involved are selected
                involved_tables = re.findall(r"\b(\w+)\b", line)
                # E.g. line: "- orders.user_id -> users.id" contains orders and users
                if len(involved_tables) >= 2:
                    t1, t2 = involved_tables[0], involved_tables[2] if len(involved_tables) > 2 else involved_tables[1]
                    if t1 in selected_tables and t2 in selected_tables:
                        pruned_relationships.append(line)
                        
            if len(pruned_relationships) > 1:
                pruned_schema_lines.append("\n" + "\n".join(pruned_relationships))

        return "\n\n".join(pruned_schema_lines)
