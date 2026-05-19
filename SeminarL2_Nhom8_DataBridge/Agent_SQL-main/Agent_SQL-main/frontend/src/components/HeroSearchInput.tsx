'use client';

import React, { useEffect, useRef, useState, FormEvent } from 'react';
import { Brain, Check, Cpu, Database, Gauge, Loader2, Mic, Square, Trash2, UserPlus, Zap } from 'lucide-react';
import { transcribeSpeech } from '@/lib/api';
import { SpeechModel } from '@/types';

interface ModelInfo {
  label: string;
  desc: string;
  provider: string;
  icon: React.ReactNode;
  isFast: boolean;
}

interface HeroSearchInputProps {
  onSubmit: (query: string) => void;
  isLoading?: boolean;
  onConnectClick?: () => void;
  onConnectionsClick?: () => void;
  activeConnectionName?: string | null;
  importedTables?: string[];
  onPreviewClick?: () => void;
  connections?: any[];
  onActivateConnection?: (id: string) => void;
  onDeleteConnection?: (id: string) => void;
  onShareConnection?: (id: string) => void;
}

export default function HeroSearchInput({
  onSubmit,
  isLoading = false,
  onConnectClick,
  onConnectionsClick,
  activeConnectionName,
  importedTables = [],
  onPreviewClick,
  connections = [],
  onActivateConnection,
  onDeleteConnection,
  onShareConnection
}: HeroSearchInputProps) {
  const [query, setQuery] = useState('');
  const [speechModel, setSpeechModel] = useState<SpeechModel>('whisper-large-v3-turbo');
  const [isRecording, setIsRecording] = useState(false);
  const [isTranscribing, setIsTranscribing] = useState(false);
  const [speechError, setSpeechError] = useState('');
  const [showConnectMenu, setShowConnectMenu] = useState(false);
  const [showModelMenu, setShowModelMenu] = useState(false);
  const connectMenuRef = useRef<HTMLDivElement | null>(null);
  const modelMenuRef = useRef<HTMLDivElement | null>(null);
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const chunksRef = useRef<BlobPart[]>([]);

  useEffect(() => {
    return () => {
      streamRef.current?.getTracks().forEach((track) => track.stop());
    };
  }, []);

  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (connectMenuRef.current && !connectMenuRef.current.contains(e.target as Node)) {
        setShowConnectMenu(false);
      }
      if (modelMenuRef.current && !modelMenuRef.current.contains(e.target as Node)) {
        setShowModelMenu(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    if (query.trim() && !isLoading) {
      onSubmit(query.trim());
    }
  };

  const handleVoiceClick = async () => {
    if (isRecording) {
      mediaRecorderRef.current?.stop();
      setIsRecording(false);
      return;
    }

    if (!navigator.mediaDevices?.getUserMedia || typeof MediaRecorder === 'undefined') {
      setSpeechError('Browser does not support audio recording.');
      return;
    }

    setSpeechError('');
    chunksRef.current = [];

    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      streamRef.current = stream;
      const recorder = new MediaRecorder(stream);

      recorder.ondataavailable = (event) => {
        if (event.data.size > 0) chunksRef.current.push(event.data);
      };

      recorder.onstop = async () => {
        stream.getTracks().forEach(track => track.stop());
        const audioBlob = new Blob(chunksRef.current, { type: 'audio/webm' });
        if (!audioBlob.size) return;

        setIsTranscribing(true);
        try {
          const result = await transcribeSpeech(audioBlob, speechModel);
          if (result.success) setQuery(result.text);
          else setSpeechError(result.error || 'Failed');
        } catch (err) {
          setSpeechError('Transcription failed.');
        } finally {
          setIsTranscribing(false);
        }
      };

      mediaRecorderRef.current = recorder;
      recorder.start();
      setIsRecording(true);
    } catch (err) {
      setSpeechError('Microphone access denied.');
    }
  };

  const modelDetails: Record<SpeechModel, ModelInfo> = {
    'whisper-large-v3-turbo': { label: 'Groq Turbo', desc: 'Instant & Reliable', provider: 'Groq', icon: <Zap size={18} color="#4ade80" />, isFast: true },
    'whisper-large-v3': { label: 'Groq Large V3', desc: 'Ultimate Accuracy', provider: 'Groq', icon: <Brain size={18} color="#4f83ff" />, isFast: true },
    'small': { label: 'Whisper Small', desc: 'Balanced Performance', provider: 'OpenAI', icon: <Gauge size={18} color="#22d3ee" />, isFast: false },
    'base': { label: 'Whisper Base', desc: 'Standard Light Model', provider: 'OpenAI', icon: <Cpu size={18} color="#94a3b8" />, isFast: false }
  };

  return (
    <div className="hero-search-box">
      <div className="hero-search-top">
        <div className="hero-credits">
          <span>60/450 credits</span>
          <button className="hero-btn-upgrade">Upgrade</button>
        </div>
        <div className="hero-powered-by">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="m12 3-1.912 5.813a2 2 0 0 1-1.275 1.275L3 12l5.813 1.912a2 2 0 0 1 1.275 1.275L12 21l1.912-5.813a2 2 0 0 1 1.275-1.275L21 12l-5.813-1.912a2 2 0 0 1-1.275-1.275L12 3Z" /></svg>
          <span>Powered by GPT-4o</span>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="hero-search-main">
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Ask any question about your data..."
          className="hero-input-field"
        />
        <button type="submit" className="hero-btn-submit" disabled={isLoading || !query.trim()}>
          {isLoading ? (
            <div className="hero-spinner"></div>
          ) : (
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="m5 12 7-7 7 7" /><path d="M12 19V5" /></svg>
          )}
        </button>
      </form>

      <div className="hero-search-bottom">
        <div className="hero-search-actions">
          <div style={{ position: 'relative' }} ref={connectMenuRef}>
            <button
              type="button"
              className={`hero-action-btn${activeConnectionName ? ' hero-action-btn-active' : ''}`}
              onClick={() => { setShowConnectMenu(!showConnectMenu); setShowModelMenu(false); }}
            >
              {activeConnectionName ? (
                <>
                  <span style={{ width: 7, height: 7, borderRadius: '50%', background: '#22c55e', display: 'inline-block', marginRight: 5 }} />
                  {activeConnectionName}
                </>
              ) : 'Connect Data'}
            </button>
            {showConnectMenu && (
              <div className="connect-dropdown">
                <div className="connect-dropdown-header">
                  <span>Connection Hub</span>
                  {activeConnectionName && (
                    <div className="connect-card-status-dot active"
                      style={{ background: '#22c55e', width: 8, height: 8 }} />
                  )}
                </div>

                {/* Connection List */}
                <div className="connect-list-scrollable" style={{ maxHeight: '300px', overflowY: 'auto', paddingRight: '4px' }}>
                  {connections && connections.length > 0 ? (
                    connections.map(conn => {
                      const isActive = conn.is_active;
                      const typeLabel = (conn.db_type || '').toUpperCase();
                      return (
                        <div
                          key={conn.id}
                          className={`connect-active-card ${isActive ? 'active' : ''}`}
                          style={{ cursor: 'pointer', marginBottom: '10px' }}
                          onClick={() => {
                            if (!isActive && onActivateConnection) {
                              onActivateConnection(conn.id);
                              setShowConnectMenu(false);
                            }
                          }}
                        >
                          <div className={`connect-card-icon ${isActive ? 'active' : ''}`}>
                            <Database size={18} />
                          </div>
                          
                          <div className="connect-card-info">
                            <div className="connect-card-meta">
                              <span className="connect-card-type-badge">{typeLabel}</span>
                              {isActive && (
                                <span className="connect-card-status-pill">
                                  <span className="pulse-dot" />
                                  Active
                                </span>
                              )}
                            </div>
                            <div className="connect-card-title">{conn.name}</div>
                          </div>

                          <div className="connect-card-actions" onClick={e => e.stopPropagation()}>
                            <button
                              type="button"
                              title="Share Connection"
                              className="action-icon-btn share"
                              onClick={(e) => {
                                e.stopPropagation();
                                setShowConnectMenu(false);
                                onShareConnection?.(conn.id);
                              }}
                            >
                              <UserPlus size={14} />
                            </button>
                            <button
                              type="button"
                              title="Delete Connection"
                              className="action-icon-btn delete"
                              onClick={(e) => {
                                e.stopPropagation();
                                onDeleteConnection?.(conn.id);
                              }}
                            >
                              <Trash2 size={14} />
                            </button>
                          </div>
                        </div>
                      );
                    })
                  ) : (
                    <div className="connect-active-card" style={{ opacity: 0.6, borderStyle: 'dashed', marginBottom: '8px' }}>
                      <div className="connect-card-icon" style={{ background: 'rgba(255,255,255,0.05)', color: 'rgba(255,255,255,0.3)' }}>
                        <Database size={20} />
                      </div>
                      <div className="connect-card-info">
                        <div className="connect-card-label">No Active Source</div>
                        <div className="connect-card-title" style={{ fontSize: 12 }}>Connect to start querying</div>
                      </div>
                    </div>
                  )}
                </div>

                <div className="connect-dropdown-actions">

                  <button
                    type="button"
                    className="connect-dropdown-item"
                    onClick={() => { setShowConnectMenu(false); onConnectionsClick?.(); }}
                  >
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25a2 2 0 0 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73l.15.1a2 2 0 0 1 1 1.72v.51a2 2 0 0 1-1 1.74l-.15.09a2 2 0 0 0-.73 2.73l.22.38a2 2 0 0 0 2.73.73l.15-.08a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2 2h.44a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08a2 2 0 0 0 2.73-.73l.22-.39a2 2 0 0 0-.73-2.73l-.15-.08a2 2 0 0 1-1-1.74v-.5a2 2 0 0 1 1-1.74l.15-.09a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08a2 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2z" /><circle cx="12" cy="12" r="3" /></svg>
                    Manage Connections
                  </button>
                  <button
                    type="button"
                    className="connect-dropdown-item"
                    onClick={() => { setShowConnectMenu(false); onConnectClick?.(); }}
                  >
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" /><polyline points="17 8 12 3 7 8" /><line x1="12" y1="3" x2="12" y2="15" /></svg>
                    Import New Data
                  </button>
                </div>
              </div>
            )}
          </div>
          <button
            type="button"
            className="hero-action-btn"
            onClick={() => onPreviewClick?.()}
            title="Preview Database Schema"
          >
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M12 20h9" /><path d="M16.5 3.5a2.12 2.12 0 0 1 3 3L7 19l-4 1 1-4Z" /></svg>
            Preview Schema
          </button>
          <button
            type="button"
            className={`hero-action-btn ${isRecording ? 'recording' : ''}`}
            onClick={handleVoiceClick}
            disabled={isLoading || isTranscribing}
          >
            {isTranscribing ? <Loader2 size={15} className="spin-icon" /> : isRecording ? <Square size={15} /> : <Mic size={15} />}
            {isTranscribing ? 'Transcribing' : isRecording ? 'Stop' : 'Voice'}
          </button>
          
          <div style={{ position: 'relative' }} ref={modelMenuRef}>
            <button
              type="button"
              className="hero-stt-select-custom"
              onClick={() => { setShowModelMenu(!showModelMenu); setShowConnectMenu(false); }}
            >
              <span>{modelDetails[speechModel].label}</span>
              <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="4"><path d="m18 15-6-6-6 6"/></svg>
            </button>

            {showModelMenu && (
              <div className="model-dropdown">
                <div className="model-dropdown-section">
                  <div className="model-dropdown-header"><i /> Groq Core</div>
                  {(['whisper-large-v3-turbo', 'whisper-large-v3'] as SpeechModel[]).map(val => (
                    <button
                      key={val}
                      type="button"
                      className={`model-dropdown-item ${speechModel === val ? 'active' : ''}`}
                      onClick={() => { setSpeechModel(val); setShowModelMenu(false); }}
                    >
                      <div className="model-icon-box">{modelDetails[val].icon}</div>
                      <div className="model-item-info">
                        <span className="model-name">{modelDetails[val].label}</span>
                        <span className="model-desc">{modelDetails[val].desc}</span>
                      </div>
                      {val === 'whisper-large-v3-turbo' && <div className="model-badge-fast"><Check size={12} /></div>}
                    </button>
                  ))}
                </div>

                <div className="model-dropdown-section">
                  <div className="model-dropdown-header"><i /> Standards</div>
                  {(['small', 'base'] as SpeechModel[]).map(val => (
                    <button
                      key={val}
                      type="button"
                      className={`model-dropdown-item ${speechModel === val ? 'active' : ''}`}
                      onClick={() => { setSpeechModel(val); setShowModelMenu(false); }}
                    >
                      <div className="model-icon-box">{modelDetails[val].icon}</div>
                      <div className="model-item-info">
                        <span className="model-name">{modelDetails[val].label}</span>
                        <span className="model-desc">{modelDetails[val].desc}</span>
                      </div>
                    </button>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
        <div className="hero-char-counter">{query.length}/3,000</div>
      </div>
      {speechError && <div className="hero-speech-error">{speechError}</div>}
    </div>
  );
}
