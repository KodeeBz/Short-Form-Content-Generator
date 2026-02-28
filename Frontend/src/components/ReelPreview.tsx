'use client';

interface ReelPreviewProps {
  videoUrl: string | null;
  isLoading: boolean;
  jobId: string;
}

export default function ReelPreview({ videoUrl, isLoading, jobId }: ReelPreviewProps) {
  return (
    <div className="phone-frame w-[300px]">
      <div className="phone-screen bg-black aspect-[9/16] relative flex items-center justify-center">
        {videoUrl ? (
          <>
            <video
              src={videoUrl}
              controls
              autoPlay
              loop
              className="w-full h-full object-cover"
            />
            {/* Download button overlay */}
            <a
              href={`/api/download/${jobId}`}
              download
              className="absolute bottom-4 right-4 bg-white/20 backdrop-blur-md hover:bg-white/30 p-3 rounded-full transition-colors"
              title="Download reel"
            >
              <svg
                xmlns="http://www.w3.org/2000/svg"
                width="20"
                height="20"
                viewBox="0 0 24 24"
                fill="none"
                stroke="white"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
              >
                <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
                <polyline points="7 10 12 15 17 10" />
                <line x1="12" y1="15" x2="12" y2="3" />
              </svg>
            </a>
          </>
        ) : (
          <div className="text-center p-6">
            {isLoading ? (
              <div className="space-y-4">
                {/* Animated loading visual */}
                <div className="relative w-24 h-24 mx-auto">
                  <div className="absolute inset-0 rounded-full border-2 border-purple-500/20" />
                  <div className="absolute inset-0 rounded-full border-2 border-transparent border-t-purple-500 animate-spin" />
                  <div className="absolute inset-3 rounded-full border-2 border-transparent border-t-pink-500 animate-spin" style={{ animationDuration: '1.5s', animationDirection: 'reverse' }} />
                  <div className="absolute inset-6 rounded-full border-2 border-transparent border-t-orange-500 animate-spin" style={{ animationDuration: '2s' }} />
                  <div className="absolute inset-0 flex items-center justify-center">
                    <span className="text-2xl">🎬</span>
                  </div>
                </div>
                <p className="text-gray-400 text-sm">Creating your reel...</p>
                <p className="text-gray-600 text-xs">This may take a few minutes</p>
              </div>
            ) : (
              <div className="space-y-3">
                <div className="w-16 h-16 mx-auto rounded-2xl bg-white/5 flex items-center justify-center">
                  <span className="text-3xl">📱</span>
                </div>
                <p className="text-gray-500 text-sm">Your reel preview will appear here</p>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
