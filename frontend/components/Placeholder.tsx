export default function Placeholder({ title, phase, description }: { title: string; phase: number; description: string }) {
  return (
    <>
      <h1>{title}</h1>
      <p className="subtitle">{description}</p>
      <div className="placeholder">
        This page becomes functional in <strong>Phase {phase}</strong> of the implementation plan.
      </div>
    </>
  );
}
