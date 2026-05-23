import { useEffect, useRef, useState } from "react";
import { VideoOff } from "lucide-react";

interface Props {
  streamUrl: string | null;
  className?: string;
}

export default function LiveFeed({ streamUrl, className = "" }: Props) {
  const videoRef = useRef<HTMLVideoElement>(null);
  const pcRef = useRef<RTCPeerConnection | null>(null);
  const [connected, setConnected] = useState(false);

  useEffect(() => {
    if (!streamUrl || !videoRef.current) return;

    let alive = true;

    const connect = async () => {
      const pc = new RTCPeerConnection();
      pcRef.current = pc;

      pc.addTransceiver("video", { direction: "recvonly" });
      pc.addTransceiver("audio", { direction: "recvonly" });

      pc.ontrack = (e) => {
        if (videoRef.current && e.streams[0]) {
          videoRef.current.srcObject = e.streams[0];
        }
      };

      pc.onconnectionstatechange = () => {
        if (!alive) return;
        setConnected(pc.connectionState === "connected");
      };

      try {
        const offer = await pc.createOffer();
        await pc.setLocalDescription(offer);

        // MediaMTX WHEP endpoint
        const whepUrl = streamUrl.replace("http://", "http://").replace(/\/?$/, "/whep");
        const res = await fetch(whepUrl, {
          method: "POST",
          headers: { "Content-Type": "application/sdp" },
          body: offer.sdp,
        });

        if (!res.ok) throw new Error("WHEP failed");
        const sdpAnswer = await res.text();
        await pc.setRemoteDescription({ type: "answer", sdp: sdpAnswer });
      } catch {
        if (alive) setConnected(false);
      }
    };

    connect();

    return () => {
      alive = false;
      pcRef.current?.close();
      pcRef.current = null;
    };
  }, [streamUrl]);

  if (!streamUrl) {
    return (
      <div className={`flex items-center justify-center bg-notion-bg-secondary ${className}`}>
        <VideoOff size={24} className="text-notion-text-secondary opacity-40" />
      </div>
    );
  }

  return (
    <div className={`relative bg-black ${className}`}>
      <video ref={videoRef} autoPlay muted playsInline className="w-full h-full object-cover" />
      {!connected && (
        <div className="absolute inset-0 flex items-center justify-center bg-black/60">
          <span className="text-xs text-white/60">Connecting…</span>
        </div>
      )}
    </div>
  );
}
