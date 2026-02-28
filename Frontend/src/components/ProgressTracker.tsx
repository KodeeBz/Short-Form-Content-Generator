'use client';

interface JobStatus {
  job_id: string;
  status: string;
  progress: number;
  message: string;
  video_url: string | null;
}

const STEPS = [
  { key: 'generating_script', label: 'Writing Script', icon: '✍️' },
  { key: 'generating_images', label: 'Creating Visuals', icon: '🎨' },
  { key: 'generating_voice', label: 'AI Voiceover', icon: '🎙️' },
  { key: 'composing_video', label: 'Composing Video', icon: '🎬' },
  { key: 'completed', label: 'Done!', icon: '✅' },
];

export default function ProgressTracker({ status }: { status: JobStatus | null }) {
  if (!status) return null;

  const currentStepIndex = STEPS.findIndex((s) => s.key === status.status);

  return (
    <div className="glass rounded-2xl p-6">
      <div className="flex items-center justify-between mb-4">
        <h3 className="font-semibold text-white">Generation Progress</h3>
        <span className="text-sm text-purple-400 font-mono">{status.progress}%</span>
      </div>

      {/* Progress bar */}
      <div className="w-full h-2 bg-white/10 rounded-full mb-6 overflow-hidden">
        <div
          className="h-full rounded-full bg-gradient-to-r from-purple-500 via-pink-500 to-orange-500 progress-bar"
          style={{ width: `${status.progress}%` }}
        />
      </div>

      {/* Steps */}
      <div className="space-y-3">
        {STEPS.map((step, i) => {
          const isActive = step.key === status.status;
          const isCompleted = i < currentStepIndex;
          const isPending = i > currentStepIndex;

          return (
            <div
              key={step.key}
              className={`flex items-center gap-3 px-3 py-2 rounded-lg transition-all ${
                isActive
                  ? 'bg-purple-500/15 border border-purple-500/30'
                  : isCompleted
                  ? 'opacity-60'
                  : 'opacity-30'
              }`}
            >
              <span className="text-lg">{step.icon}</span>
              <span
                className={`text-sm font-medium ${
                  isActive ? 'text-purple-200' : 'text-gray-400'
                }`}
              >
                {step.label}
              </span>
              {isActive && (
                <div className="ml-auto flex items-center gap-1">
                  <div className="w-1.5 h-1.5 rounded-full bg-purple-400 animate-pulse" />
                  <span className="text-xs text-purple-300">{status.message}</span>
                </div>
              )}
              {isCompleted && (
                <span className="ml-auto text-green-400 text-xs">Done</span>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
