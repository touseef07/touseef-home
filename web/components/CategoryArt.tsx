// Simple line drawings used in place of product photos, since the products are fictional.
const DRAWINGS: Record<string, string> = {
  dining: 'M20 60a40 40 0 1 0 80 0a40 40 0 1 0-80 0M36 60a24 24 0 1 0 48 0a24 24 0 1 0-48 0M10 30v22a6 6 0 0 0 6 6M10 58v36M110 28c-7 6-8 22-4 32h4v34',
  kitchen: 'M24 50h72v28a16 16 0 0 1-16 16H40a16 16 0 0 1-16-16zM12 58h12M96 58h12M30 50c0-12 60-12 60 0M60 41v-7M46 24c-4-5 4-7 0-12M74 24c-4-5 4-7 0-12',
  bedding: 'M12 34v60M12 80h96v14M108 80V64a10 10 0 0 0-10-10H46v26M18 66a10 10 0 1 0 20 0a10 10 0 1 0-20 0M58 54v26M74 54v26M90 54v26',
  lighting: 'M42 20h36l14 36H28zM60 56v36M42 98h36M60 92c-10 0-14 6-14 6M60 92c10 0 14 6 14 6M76 56v14',
  decor: 'M50 16h20M53 16c0 16-19 24-19 46c0 18 10 28 14 36h24c4-8 14-18 14-36c0-22-19-30-19-46M36 54c8 6 16-6 24 0s16-6 24 0M36 68c8 6 16-6 24 0s16-6 24 0',
  storage: 'M22 44h76l-8 52H30zM36 44c0-30 48-30 48 0M26 62h68M29 79h62M46 44l4 52M74 44l-4 52M60 44v52',
};

export function CategoryArt({ category }: { category: string }) {
  return (
    <div className={`art art-${category}`} aria-hidden="true">
      <svg viewBox="0 0 120 112" fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round">
        <path d={DRAWINGS[category] ?? DRAWINGS.storage} />
      </svg>
    </div>
  );
}
