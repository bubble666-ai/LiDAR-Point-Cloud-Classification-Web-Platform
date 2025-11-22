import { useEffect, useMemo, useRef } from 'react';
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';

const CLASS_COLORS = {
  0: '#f97316',
  1: '#22c55e',
  2: '#0ea5e9',
  3: '#a855f7',
  4: '#64748b',
};
const DEFAULT_COLOR = '#f1f5f9';

function hexToRgbFloats(hex) {
  const value = hex.replace('#', '');
  const bigint = parseInt(value, 16);
  const r = (bigint >> 16) & 255;
  const g = (bigint >> 8) & 255;
  const b = bigint & 255;
  return [r / 255, g / 255, b / 255];
}

export default function PointCloudViewer({ points = [] }) {
  const containerRef = useRef(null);
  const animationFrameRef = useRef(null);

  const geometryData = useMemo(() => {
    if (!points.length) {
      return null;
    }
    const positions = new Float32Array(points.length * 3);
    const colors = new Float32Array(points.length * 3);
    let maxRadius = 1;

    // First pass: Calculate centroid
    let sumX = 0, sumY = 0, sumZ = 0;
    points.forEach((p) => {
      sumX += p.x;
      sumY += p.y;
      sumZ += p.z;
    });
    const centerX = sumX / points.length;
    const centerY = sumY / points.length;
    const centerZ = sumZ / points.length;

    // Second pass: Find max radius relative to centroid
    maxRadius = 0;
    points.forEach((p) => {
      const dist = Math.sqrt((p.x - centerX) ** 2 + (p.y - centerY) ** 2 + (p.z - centerZ) ** 2);
      if (dist > maxRadius) maxRadius = dist;
    });

    const scale = maxRadius > 0 ? 1 / maxRadius : 1;

    // Third pass: Fill positions and colors
    points.forEach((point, index) => {
      const offset = index * 3;
      // Center and scale points to fit in unit sphere
      positions[offset] = (point.x - centerX) * scale;
      positions[offset + 1] = (point.y - centerY) * scale;
      positions[offset + 2] = (point.z - centerZ) * scale;

      const color = hexToRgbFloats(CLASS_COLORS[point.classId] || DEFAULT_COLOR);
      colors[offset] = color[0];
      colors[offset + 1] = color[1];
      colors[offset + 2] = color[2];
    });

    return { positions, colors, boundingRadius: 1 };
  }, [points]);

  useEffect(() => {
    if (!geometryData || !containerRef.current) {
      return undefined;
    }

    const isJsDom = typeof navigator !== 'undefined' && /jsdom/i.test(navigator.userAgent);
    if (isJsDom) {
      return undefined;
    }

    const { positions, colors, boundingRadius } = geometryData;
    const container = containerRef.current;
    const scene = new THREE.Scene();
    scene.background = new THREE.Color('#0f172a');

    const camera = new THREE.PerspectiveCamera(60, 1, 0.1, 5000);
    camera.position.set(0, 0, boundingRadius * 2);

    let renderer;
    try {
      renderer = new THREE.WebGLRenderer({ antialias: true });
    } catch (error) {
      console.warn('WebGL renderer initialization failed:', error);
      container.innerHTML =
        '<p class=\"viewer-fallback\">3D rendering is not supported in this environment.</p>';
      return undefined;
    }
    renderer.setPixelRatio(window.devicePixelRatio);
    const resizeRenderer = () => {
      const width = container.clientWidth || 600;
      const height = container.clientHeight || 400;
      renderer.setSize(width, height);
      camera.aspect = width / height;
      camera.updateProjectionMatrix();
    };
    resizeRenderer();
    container.innerHTML = '';
    container.appendChild(renderer.domElement);

    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
    geometry.setAttribute('color', new THREE.BufferAttribute(colors, 3));

    const material = new THREE.PointsMaterial({
      size: 0.05,
      vertexColors: true,
      sizeAttenuation: true,
    });

    const cloud = new THREE.Points(geometry, material);
    scene.add(cloud);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.08;

    const animate = () => {
      controls.update();
      renderer.render(scene, camera);
      animationFrameRef.current = requestAnimationFrame(animate);
    };
    animate();

    window.addEventListener('resize', resizeRenderer);

    return () => {
      cancelAnimationFrame(animationFrameRef.current);
      window.removeEventListener('resize', resizeRenderer);
      controls.dispose();
      geometry.dispose();
      material.dispose();
      renderer.dispose();
      if (renderer.domElement.parentNode === container) {
        container.removeChild(renderer.domElement);
      }
    };
  }, [geometryData]);

  if (!points.length) {
    return <p>No points to visualize yet. Upload a point cloud to see results.</p>;
  }

  return (
    <div className="point-cloud-viewer">
      <h2>3D Viewer</h2>
      <div className="viewer-canvas" ref={containerRef} data-testid="point-cloud-canvas" aria-label="Point cloud viewer" />
    </div>
  );
}
