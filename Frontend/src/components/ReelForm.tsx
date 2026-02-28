'use client';

import { useState } from 'react';

interface ReelFormProps {
  onGenerate: (data: {
    prompt: string;
    num_scenes: number;
    duration_per_scene: number;
    aspect_ratio: string;
    add_voiceover: boolean;
    style: string;
    voice: string;
  }) => void;
  isLoading: boolean;
}

const STYLE_OPTIONS = [
  { value: 'cinematic', label: 'Cinematic', emoji: '🎬' },
  { value: 'anime', label: 'Anime', emoji: '🎨' },
  { value: 'photorealistic', label: 'Photorealistic', emoji: '📸' },
  { value: 'digital art', label: 'Digital Art', emoji: '🖼️' },
  { value: 'watercolor', label: 'Watercolor', emoji: '🎨' },
  { value: '3d render', label: '3D Render', emoji: '💎' },
  { value: 'minimalist', label: 'Minimalist', emoji: '⚪' },
  { value: 'retro vintage', label: 'Retro', emoji: '📼' },
];

const ASPECT_OPTIONS = [
  { value: '9:16', label: '9:16', desc: 'Reels / TikTok' },
  { value: '1:1', label: '1:1', desc: 'Square' },
  { value: '16:9', label: '16:9', desc: 'Landscape' },
];

const VOICE_OPTIONS = [
  { value: 'en-US-ChristopherNeural', label: 'Christopher', desc: 'Male US', emoji: '🇺🇸' },
  { value: 'en-US-JennyNeural', label: 'Jenny', desc: 'Female US', emoji: '🇺🇸' },
  { value: 'en-GB-RyanNeural', label: 'Ryan', desc: 'Male UK', emoji: '🇬🇧' },
  { value: 'en-GB-SoniaNeural', label: 'Sonia', desc: 'Female UK', emoji: '🇬🇧' },
  { value: 'en-AU-WilliamNeural', label: 'William', desc: 'Male AU', emoji: '🇦🇺' },
  { value: 'en-AU-NatashaNeural', label: 'Natasha', desc: 'Female AU', emoji: '🇦🇺' },
];

export default function ReelForm({ onGenerate, isLoading }: ReelFormProps) {
  const [prompt, setPrompt] = useState('');
  const [numScenes, setNumScenes] = useState(5);
  const [duration, setDuration] = useState(3);
  const [aspectRatio, setAspectRatio] = useState('9:16');
  const [addVoiceover, setAddVoiceover] = useState(true);
  const [style, setStyle] = useState('cinematic');
  const [voice, setVoice] = useState('en-US-ChristopherNeural');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!prompt.trim()) return;

    onGenerate({
      prompt: prompt.trim(),
      num_scenes: numScenes,
      duration_per_scene: duration,
      aspect_ratio: aspectRatio,
      add_voiceover: addVoiceover,
      style,
      voice,
    });
  };

  return (
    <form onSubmit={handleSubmit} className="max-w-3xl mx-auto">
      <div className="gradient-border rounded-2xl p-8 space-y-8 relative z-[1]">
        {/* Prompt Input */}
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-2">
            What's your reel about?
          </label>
          <textarea
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            placeholder="e.g., 5 mind-blowing facts about the ocean, a day in the life of a software engineer, top travel destinations in 2026..."
            rows={3}
            maxLength={500}
            className="w-full bg-white/5 border border-white/10 rounded-xl p-4 text-white placeholder-gray-500 focus:outline-none focus:border-purple-500/50 focus:ring-1 focus:ring-purple-500/30 resize-none transition-all"
          />
          <p className="text-xs text-gray-500 mt-1 text-right">
            {prompt.length}/500
          </p>
        </div>

        {/* Visual Style */}
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-3">
            Visual Style
          </label>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
            {STYLE_OPTIONS.map((opt) => (
              <button
                key={opt.value}
                type="button"
                onClick={() => setStyle(opt.value)}
                className={`px-3 py-2.5 rounded-xl text-sm font-medium transition-all ${
                  style === opt.value
                    ? 'bg-purple-500/30 border-purple-500/50 text-purple-200 border'
                    : 'bg-white/5 border border-white/10 text-gray-400 hover:bg-white/10'
                }`}
              >
                <span className="mr-1.5">{opt.emoji}</span>
                {opt.label}
              </button>
            ))}
          </div>
        </div>

        {/* Aspect Ratio */}
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-3">
            Aspect Ratio
          </label>
          <div className="flex gap-3">
            {ASPECT_OPTIONS.map((opt) => (
              <button
                key={opt.value}
                type="button"
                onClick={() => setAspectRatio(opt.value)}
                className={`flex-1 py-3 rounded-xl text-center transition-all ${
                  aspectRatio === opt.value
                    ? 'bg-purple-500/30 border-purple-500/50 border'
                    : 'bg-white/5 border border-white/10 hover:bg-white/10'
                }`}
              >
                <div className="font-bold text-sm">{opt.label}</div>
                <div className="text-xs text-gray-400 mt-0.5">{opt.desc}</div>
              </button>
            ))}
          </div>
        </div>

        {/* Scenes & Duration row */}
        <div className="grid grid-cols-2 gap-6">
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Number of Scenes: <span className="text-purple-400">{numScenes}</span>
            </label>
            <input
              type="range"
              min={2}
              max={10}
              value={numScenes}
              onChange={(e) => setNumScenes(Number(e.target.value))}
              className="w-full accent-purple-500"
            />
            <div className="flex justify-between text-xs text-gray-500 mt-1">
              <span>2</span>
              <span>10</span>
            </div>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Duration/Scene: <span className="text-purple-400">{duration}s</span>
            </label>
            <input
              type="range"
              min={1.5}
              max={8}
              step={0.5}
              value={duration}
              onChange={(e) => setDuration(Number(e.target.value))}
              className="w-full accent-purple-500"
            />
            <div className="flex justify-between text-xs text-gray-500 mt-1">
              <span>1.5s</span>
              <span>8s</span>
            </div>
          </div>
        </div>

        {/* Voiceover Toggle */}
        <div className="space-y-3">
          <div className="flex items-center justify-between bg-white/5 rounded-xl p-4">
            <div>
              <p className="font-medium text-white text-sm">AI Voiceover</p>
              <p className="text-xs text-gray-400">Edge-TTS narration over each scene (free)</p>
            </div>
            <button
              type="button"
              onClick={() => setAddVoiceover(!addVoiceover)}
              className={`relative w-12 h-6 rounded-full transition-colors ${
                addVoiceover ? 'bg-purple-500' : 'bg-white/20'
              }`}
            >
              <span
                className={`absolute top-0.5 left-0.5 w-5 h-5 rounded-full bg-white transition-transform ${
                  addVoiceover ? 'translate-x-6' : 'translate-x-0'
                }`}
              />
            </button>
          </div>

          {/* Voice Selection (shown when voiceover is enabled) */}
          {addVoiceover && (
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
              {VOICE_OPTIONS.map((opt) => (
                <button
                  key={opt.value}
                  type="button"
                  onClick={() => setVoice(opt.value)}
                  className={`px-3 py-2 rounded-lg text-xs font-medium transition-all ${
                    voice === opt.value
                      ? 'bg-purple-500/30 border-purple-500/50 text-purple-200 border'
                      : 'bg-white/5 border border-white/10 text-gray-400 hover:bg-white/10'
                  }`}
                >
                  <span className="mr-1">{opt.emoji}</span>
                  {opt.label}
                  <span className="block text-[10px] opacity-60 mt-0.5">{opt.desc}</span>
                </button>
              ))}
            </div>
          )}
        </div>

        {/* Estimated time */}
        <div className="text-center text-xs text-gray-500">
          Estimated time: ~{Math.ceil(numScenes * (addVoiceover ? 25 : 15))}s
          {' | '}Total duration: ~{(numScenes * duration).toFixed(1)}s reel
        </div>

        {/* Generate Button */}
        <button
          type="submit"
          disabled={isLoading || !prompt.trim()}
          className="w-full py-4 rounded-xl font-bold text-lg bg-gradient-to-r from-purple-600 via-pink-500 to-orange-500 hover:from-purple-500 hover:via-pink-400 hover:to-orange-400 disabled:opacity-40 disabled:cursor-not-allowed transition-all transform hover:scale-[1.02] active:scale-[0.98]"
        >
          {isLoading ? (
            <span className="flex items-center justify-center gap-2">
              <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24">
                <circle
                  className="opacity-25"
                  cx="12"
                  cy="12"
                  r="10"
                  stroke="currentColor"
                  strokeWidth="4"
                  fill="none"
                />
                <path
                  className="opacity-75"
                  fill="currentColor"
                  d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"
                />
              </svg>
              Generating...
            </span>
          ) : (
            'Generate Reel'
          )}
        </button>
      </div>
    </form>
  );
}
