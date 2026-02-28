'use client';

import { useState, useEffect, useCallback } from 'react';
import ReelForm from '@/components/ReelForm';
import ProgressTracker from '@/components/ProgressTracker';
import ReelPreview from '@/components/ReelPreview';
import ScriptPreview from '@/components/ScriptPreview';

interface ReelScript {
  title: string;
  scenes: {
    scene_number: number;
    narration: string;
    image_prompt: string;
    text_overlay: string | null;
  }[];
  hashtags: string[];
}

interface JobStatus {
  job_id: string;
  status: string;
  progress: number;
  message: string;
  video_url: string | null;
  script: ReelScript | null;
}

export default function Home() {
  const [jobId, setJobId] = useState<string | null>(null);
  const [jobStatus, setJobStatus] = useState<JobStatus | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isGenerating, setIsGenerating] = useState(false);

  const pollStatus = useCallback(async (id: string) => {
    try {
      const res = await fetch(`/api/status/${id}`);
      if (!res.ok) throw new Error('Failed to fetch status');
      const data: JobStatus = await res.json();
      setJobStatus(data);

      if (data.status === 'completed' || data.status === 'failed') {
        setIsGenerating(false);
        if (data.status === 'failed') {
          setError(data.message);
        }
      }
    } catch (err) {
      console.error('Polling error:', err);
    }
  }, []);

  useEffect(() => {
    if (!jobId || !isGenerating) return;

    const interval = setInterval(() => pollStatus(jobId), 2000);
    return () => clearInterval(interval);
  }, [jobId, isGenerating, pollStatus]);

  const handleGenerate = async (formData: {
    prompt: string;
    num_scenes: number;
    duration_per_scene: number;
    aspect_ratio: string;
    add_voiceover: boolean;
    style: string;
    voice: string;
  }) => {
    setError(null);
    setJobStatus(null);
    setIsGenerating(true);

    try {
      const res = await fetch('/api/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData),
      });

      if (!res.ok) {
        const errData = await res.json();
        throw new Error(errData.detail || 'Failed to start generation');
      }

      const data: JobStatus = await res.json();
      setJobId(data.job_id);
      setJobStatus(data);
    } catch (err: any) {
      setError(err.message);
      setIsGenerating(false);
    }
  };

  const handleReset = () => {
    setJobId(null);
    setJobStatus(null);
    setError(null);
    setIsGenerating(false);
  };

  return (
    <main className="min-h-screen p-4 md:p-8">
      {/* Header */}
      <div className="text-center mb-10">
        <h1 className="text-5xl md:text-6xl font-bold gradient-text mb-3">
          AI Reel Generator
        </h1>
        <p className="text-gray-400 text-lg max-w-2xl mx-auto">
          Transform your ideas into stunning social media reels — powered by Groq, Pollinations.ai & Edge-TTS — <span className="text-green-400 font-semibold">100% free</span>
        </p>
      </div>

      <div className="max-w-7xl mx-auto">
        {!jobId ? (
          /* Step 1: Input form */
          <ReelForm onGenerate={handleGenerate} isLoading={isGenerating} />
        ) : (
          /* Step 2: Generation progress & preview */
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            {/* Left: Progress + Script */}
            <div className="space-y-6">
              <ProgressTracker status={jobStatus} />

              {error && (
                <div className="glass rounded-2xl p-6 border border-red-500/30 bg-red-500/5">
                  <p className="text-red-400 font-medium">Generation Failed</p>
                  <p className="text-red-300/70 text-sm mt-1">{error}</p>
                  <button
                    onClick={handleReset}
                    className="mt-4 px-4 py-2 bg-red-500/20 hover:bg-red-500/30 rounded-lg text-red-300 text-sm transition-colors"
                  >
                    Try Again
                  </button>
                </div>
              )}

              {jobStatus?.script && <ScriptPreview script={jobStatus.script} />}

              {jobStatus?.status === 'completed' && (
                <button
                  onClick={handleReset}
                  className="w-full py-3 rounded-xl bg-white/10 hover:bg-white/15 text-white font-medium transition-colors"
                >
                  Create Another Reel
                </button>
              )}
            </div>

            {/* Right: Video Preview */}
            <div className="flex justify-center">
              <ReelPreview
                videoUrl={jobStatus?.video_url || null}
                isLoading={isGenerating}
                jobId={jobId}
              />
            </div>
          </div>
        )}
      </div>
    </main>
  );
}
