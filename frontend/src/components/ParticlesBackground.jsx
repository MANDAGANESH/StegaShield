export default function ParticlesBackground() {

  return (
    <div
      style={{
        position: "fixed",
        inset: 0,
        zIndex: 0,
        background: "linear-gradient(135deg, #0f172a, #1e1b4b, #312e81)",
        backgroundSize: "200% 200%",
        animation: "gradientMove 12s ease infinite"
      }}
    >
      <style>
        {`
          @keyframes gradientMove {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
          }
        `}
      </style>
    </div>
  );
}