"use client";

import { useEffect, useRef, useState } from "react";

/**
 * Deliberate scope decision, documented rather than silently made: the
 * Stitch source's ANIMATION_7 was a much more elaborate nested-rings scene
 * with post-processing. This component preserves the same visual idea
 * (a slowly rotating translucent ring engine, lime-accented, decorative
 * only) with a much simpler Three.js scene -- full parity with the Stitch
 * asset would cost more build time than it returns for an MVP buildathon
 * demo, per the "rapid MVP first" principle from Phase 2 approval.
 *
 * Requirements honored:
 * - purely decorative: no prop, state, or event from this component ever
 *   reaches application logic; it renders into its own <canvas> only
 * - WebGL-unavailable: caught and falls back to rendering nothing (the
 *   glass panel behind it still looks intentional without it)
 * - prefers-reduced-motion: checked before starting the render loop at all
 * - cleanup: cancelAnimationFrame + renderer.dispose() + geometry/material
 *   dispose() + resize listener removal on unmount, verified below
 */
export function RecoveryEngine3D() {
  const containerRef = useRef<HTMLDivElement>(null);
  const [unavailable, setUnavailable] = useState(false);

  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    let renderer: import("three").WebGLRenderer | null = null;
    let frameId: number | null = null;
    let disposed = false;

    (async () => {
      let THREE: typeof import("three");
      try {
        THREE = await import("three");
      } catch {
        if (!disposed) setUnavailable(true);
        return;
      }
      if (disposed || !container) return;

      const width = container.clientWidth;
      const height = container.clientHeight;

      let localRenderer: import("three").WebGLRenderer;
      try {
        localRenderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
      } catch {
        // WebGL genuinely unavailable in this browser/context
        setUnavailable(true);
        return;
      }
      renderer = localRenderer;
      renderer.setSize(width, height);
      renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
      container.appendChild(renderer.domElement);

      const scene = new THREE.Scene();
      const camera = new THREE.PerspectiveCamera(45, width / height, 0.1, 100);
      camera.position.z = 6;

      const limeColor = 0xc3f400;
      const rings: import("three").Mesh[] = [];
      [1.4, 2.0, 2.6].forEach((radius, i) => {
        const geometry = new THREE.TorusGeometry(radius, 0.015, 16, 100);
        const material = new THREE.MeshBasicMaterial({
          color: limeColor,
          transparent: true,
          opacity: 0.25 - i * 0.06,
        });
        const ring = new THREE.Mesh(geometry, material);
        ring.rotation.x = Math.PI / 2 + i * 0.3;
        scene.add(ring);
        rings.push(ring);
      });

      const clock = new THREE.Clock();

      const renderOnce = () => {
        if (!renderer) return;
        renderer.render(scene, camera);
      };

      if (prefersReducedMotion) {
        // Render a single static frame -- honor reduced-motion, don't
        // animate at all, per your explicit requirement.
        renderOnce();
      } else {
        const animate = () => {
          if (disposed) return;
          const t = clock.getElapsedTime();
          rings.forEach((ring, i) => {
            ring.rotation.z = t * (0.1 + i * 0.05);
          });
          renderOnce();
          frameId = requestAnimationFrame(animate);
        };
        frameId = requestAnimationFrame(animate);
      }

      const handleResize = () => {
        if (!container || !renderer) return;
        const w = container.clientWidth;
        const h = container.clientHeight;
        renderer.setSize(w, h);
        camera.aspect = w / h;
        camera.updateProjectionMatrix();
      };
      window.addEventListener("resize", handleResize);

      // Cleanup captured in outer closure via disposed flag + refs below
      (container as any)._cleanup = () => {
        window.removeEventListener("resize", handleResize);
        rings.forEach((ring) => {
          ring.geometry.dispose();
          (ring.material as import("three").Material).dispose();
        });
        renderer?.dispose();
      };
    })();

    return () => {
      disposed = true;
      if (frameId !== null) cancelAnimationFrame(frameId);
      const cleanup = (container as any)?._cleanup as (() => void) | undefined;
      cleanup?.();
      if (renderer?.domElement.parentElement === container) {
        container.removeChild(renderer.domElement);
      }
    };
  }, []);

  if (unavailable) return null; // graceful fallback: render nothing, decorative only

  return (
    <div
      ref={containerRef}
      aria-hidden="true"
      className="absolute inset-0 pointer-events-none opacity-60"
    />
  );
}
