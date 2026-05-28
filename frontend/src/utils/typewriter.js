/**
 * Animate text character-by-character (typing effect).
 * @returns {() => void} cancel
 */
export function animateTypewriter(fullText, onUpdate, speedMs = 12, onComplete) {
  let index = 0;
  onUpdate("");

  const timer = setInterval(() => {
    index += 1;
    const partial = fullText.slice(0, index);
    onUpdate(partial);
    if (index >= fullText.length) {
      clearInterval(timer);
      onComplete?.();
    }
  }, speedMs);

  return () => clearInterval(timer);
}
