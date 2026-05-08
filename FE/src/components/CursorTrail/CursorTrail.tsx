import { useEffect, useRef, useState } from 'react';
import styles from './CursorTrail.module.css';

interface Dot {
  element: HTMLDivElement;
  inUse: boolean;
}

const MAX_DOTS = 50; // Maximum number of dots in the pool

// Detect device performance capability
const detectPerformanceLevel = (): 'high' | 'medium' | 'low' => {
  // Check for hardware concurrency (CPU cores)
  const cores = navigator.hardwareConcurrency || 2;
  
  // Check for device memory (if available)
  const memory = (navigator as any).deviceMemory || 4;
  
  // High performance: 4+ cores and 4GB+ RAM
  if (cores >= 4 && memory >= 4) return 'high';
  
  // Low performance: 2 cores or less, or low memory
  if (cores <= 2 || memory < 2) return 'low';
  
  // Medium performance: everything else
  return 'medium';
};

export const CursorTrail = () => {
  const containerRef = useRef<HTMLDivElement>(null);
  const dotPoolRef = useRef<Dot[]>([]);
  const [isInitialized, setIsInitialized] = useState(false);
  const rafIdRef = useRef<number | null>(null);
  const pendingPositionRef = useRef<{ x: number; y: number } | null>(null);
  const frameCounterRef = useRef<number>(0);
  const performanceLevelRef = useRef<'high' | 'medium' | 'low'>(detectPerformanceLevel());

  // Get an available dot from the pool
  const getDotFromPool = (): Dot | null => {
    return dotPoolRef.current.find(dot => !dot.inUse) || null;
  };

  // Return a dot to the pool after animation completes
  const returnDotToPool = (dot: Dot) => {
    dot.inUse = false;
    dot.element.classList.remove(styles.active);
  };

  // Create a dot at the specified position
  const createDot = (x: number, y: number) => {
    const dot = getDotFromPool();
    if (!dot) return; // Pool is full, skip creating new dot

    dot.inUse = true;
    
    // Position the dot using CSS transform translate
    dot.element.style.transform = `translate(${x}px, ${y}px)`;
    
    // Trigger fade-out animation
    dot.element.classList.add(styles.active);

    // Return dot to pool after animation completes (800ms as per CSS)
    setTimeout(() => {
      returnDotToPool(dot);
    }, 800);
  };

  // Handle mouse movement with requestAnimationFrame and performance-based throttling
  const handleMouseMove = (e: MouseEvent) => {
    // Store the latest mouse position
    pendingPositionRef.current = { x: e.clientX, y: e.clientY };

    // If we already have a pending animation frame, don't schedule another
    if (rafIdRef.current !== null) return;

    // Schedule the dot creation for the next animation frame
    rafIdRef.current = requestAnimationFrame(() => {
      if (pendingPositionRef.current) {
        frameCounterRef.current++;
        
        // Adjust dot creation frequency based on device performance
        const performanceLevel = performanceLevelRef.current;
        let shouldCreateDot = false;
        
        if (performanceLevel === 'high') {
          // High performance: create dot every frame
          shouldCreateDot = true;
        } else if (performanceLevel === 'medium') {
          // Medium performance: create dot every 2 frames
          shouldCreateDot = frameCounterRef.current % 2 === 0;
        } else {
          // Low performance: create dot every 3 frames
          shouldCreateDot = frameCounterRef.current % 3 === 0;
        }
        
        if (shouldCreateDot) {
          const { x, y } = pendingPositionRef.current;
          createDot(x, y);
        }
        
        pendingPositionRef.current = null;
      }
      rafIdRef.current = null;
    });
  };

  // Initialize dot pool on mount
  useEffect(() => {
    if (!containerRef.current) return;

    // Create dot pool
    const pool: Dot[] = [];
    for (let i = 0; i < MAX_DOTS; i++) {
      const dotElement = document.createElement('div');
      dotElement.className = styles.dot;
      containerRef.current.appendChild(dotElement);
      
      pool.push({
        element: dotElement,
        inUse: false,
      });
    }

    dotPoolRef.current = pool;
    setIsInitialized(true);

    return () => {
      // Cleanup: remove all dots from DOM
      pool.forEach(dot => {
        dot.element.remove();
      });
      dotPoolRef.current = [];
    };
  }, []);

  // Add mousemove event listener
  useEffect(() => {
    if (!isInitialized) return;

    window.addEventListener('mousemove', handleMouseMove);

    return () => {
      window.removeEventListener('mousemove', handleMouseMove);
      
      // Cancel any pending animation frame
      if (rafIdRef.current !== null) {
        cancelAnimationFrame(rafIdRef.current);
        rafIdRef.current = null;
      }
    };
  }, [isInitialized]);

  return (
    <div 
      ref={containerRef} 
      className={styles.cursorTrailContainer}
      aria-hidden="true"
    />
  );
};
