'use client';

import { useState } from 'react';

interface Scene {
  scene_number: number;
  narration: string;
  image_prompt: string;
  text_overlay: string | null;
}

interface Script {
  title: string;
  scenes: Scene[];
  hashtags: string[];
}

export default function ScriptPreview({ script }: { script: Script }) {
  const [isExpanded, setIsExpanded] = useState(false);

  return (
    <div className="glass rounded-2xl p-6">
      <button
        onClick={() => setIsExpanded(!isExpanded)}
        className="w-full flex items-center justify-between"
      >
        <h3 className="font-semibold text-white text-left">
          📝 Script: {script.title}
        </h3>
        <svg
          xmlns="http://www.w3.org/2000/svg"
          width="20"
          height="20"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          strokeWidth="2"
          strokeLinecap="round"
          strokeLinejoin="round"
          className={`text-gray-400 transition-transform ${isExpanded ? 'rotate-180' : ''}`}
        >
          <polyline points="6 9 12 15 18 9" />
        </svg>
      </button>

      {isExpanded && (
        <div className="mt-4 space-y-4">
          {script.scenes.map((scene) => (
            <div
              key={scene.scene_number}
              className="bg-white/5 rounded-xl p-4 space-y-2"
            >
              <div className="flex items-center gap-2">
                <span className="bg-purple-500/20 text-purple-300 px-2 py-0.5 rounded-md text-xs font-mono">
                  Scene {scene.scene_number}
                </span>
                {scene.text_overlay && (
                  <span className="bg-pink-500/20 text-pink-300 px-2 py-0.5 rounded-md text-xs">
                    {scene.text_overlay}
                  </span>
                )}
              </div>
              <p className="text-gray-300 text-sm leading-relaxed">
                🎙️ {scene.narration}
              </p>
              <p className="text-gray-500 text-xs">
                🎨 {scene.image_prompt.substring(0, 100)}...
              </p>
            </div>
          ))}

          {/* Hashtags */}
          <div className="flex flex-wrap gap-2 pt-2">
            {script.hashtags.map((tag, i) => (
              <span
                key={i}
                className="text-xs bg-white/5 text-gray-400 px-2 py-1 rounded-md"
              >
                #{tag}
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
