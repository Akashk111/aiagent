"use client";

import { useRef } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import { Float, MeshDistortMaterial, Sparkles } from "@react-three/drei";
import * as THREE from "three";

interface OrbMeshProps {
  isHovered: boolean;
}

function OrbCore({ isHovered }: OrbMeshProps) {
  const groupRef = useRef<THREE.Group>(null);
  const coreRef = useRef<THREE.Mesh>(null);
  const ringOneRef = useRef<THREE.Mesh>(null);
  const ringTwoRef = useRef<THREE.Mesh>(null);
  const glowLightRef = useRef<THREE.PointLight>(null);

  useFrame((state, delta) => {
    const t = state.clock.getElapsedTime();

    // Gentle mouse-responsive tilt + continuous rotation
    if (groupRef.current) {
      const targetRotY = state.pointer.x * 0.45;
      const targetRotX = -state.pointer.y * 0.3;
      groupRef.current.rotation.y = THREE.MathUtils.lerp(
        groupRef.current.rotation.y,
        targetRotY,
        0.06
      );
      groupRef.current.rotation.x = THREE.MathUtils.lerp(
        groupRef.current.rotation.x,
        targetRotX,
        0.06
      );
    }

    // Core gentle rotation & subtle pulse
    if (coreRef.current) {
      coreRef.current.rotation.y += delta * (isHovered ? 0.55 : 0.28);
      coreRef.current.rotation.z += delta * 0.12;
      const pulse = 1 + Math.sin(t * 2.2) * (isHovered ? 0.04 : 0.022);
      coreRef.current.scale.setScalar(pulse);
    }

    // Orbital energy rings
    if (ringOneRef.current) {
      ringOneRef.current.rotation.z += delta * 0.35;
      ringOneRef.current.rotation.x = Math.PI / 3 + Math.sin(t * 0.6) * 0.08;
    }

    if (ringTwoRef.current) {
      ringTwoRef.current.rotation.z -= delta * 0.25;
      ringTwoRef.current.rotation.y = -Math.PI / 4 + Math.cos(t * 0.5) * 0.08;
    }

    // Subtle pulsing point light
    if (glowLightRef.current) {
      glowLightRef.current.intensity =
        (isHovered ? 4.2 : 3.0) + Math.sin(t * 2.5) * 0.6;
    }
  });

  return (
    <group ref={groupRef}>
      <pointLight
        ref={glowLightRef}
        position={[0, 0, 2.2]}
        color="#00D4FF"
        intensity={3}
        distance={8}
      />

      <Float speed={2} rotationIntensity={0.25} floatIntensity={0.45}>
        {/* Primary Glowing AI Sphere */}
        <mesh ref={coreRef}>
          <sphereGeometry args={[1.15, 64, 64]} />
          <MeshDistortMaterial
            color="#1d4ed8"
            emissive="#3987FF"
            emissiveIntensity={isHovered ? 0.85 : 0.55}
            roughness={0.16}
            metalness={0.85}
            distort={isHovered ? 0.34 : 0.24}
            speed={isHovered ? 2.6 : 1.8}
          />
        </mesh>

        {/* Inner Cyan/Purple Fresnel-like Wireframe Halo */}
        <mesh scale={1.24}>
          <icosahedronGeometry args={[1, 2]} />
          <meshBasicMaterial
            color="#00D4FF"
            wireframe
            transparent
            opacity={isHovered ? 0.22 : 0.12}
          />
        </mesh>

        {/* Orbital Ring 1 (Cyan) */}
        <mesh ref={ringOneRef} rotation={[Math.PI / 3, 0.2, 0]}>
          <torusGeometry args={[1.62, 0.018, 16, 100]} />
          <meshStandardMaterial
            color="#00D4FF"
            emissive="#00D4FF"
            emissiveIntensity={1.4}
            transparent
            opacity={0.75}
          />
        </mesh>

        {/* Orbital Ring 2 (Purple) */}
        <mesh ref={ringTwoRef} rotation={[-Math.PI / 3, -0.3, 0]}>
          <torusGeometry args={[1.82, 0.014, 16, 100]} />
          <meshStandardMaterial
            color="#8B5CF6"
            emissive="#8B5CF6"
            emissiveIntensity={1.3}
            transparent
            opacity={0.65}
          />
        </mesh>
      </Float>

      {/* Soft Particle Field Around the Orb */}
      <Sparkles
        count={42}
        scale={4.2}
        size={2.2}
        speed={0.45}
        opacity={0.75}
        color="#00D4FF"
      />
      <Sparkles
        count={24}
        scale={4.6}
        size={2.6}
        speed={0.3}
        opacity={0.55}
        color="#8B5CF6"
      />
    </group>
  );
}

export function AssistantOrbScene({ isHovered }: OrbMeshProps) {
  return (
    <Canvas
      camera={{ position: [0, 0, 5.2], fov: 42 }}
      dpr={[1, 2]}
      gl={{ antialias: true, alpha: true }}
      className="h-full w-full"
    >
      <ambientLight intensity={0.45} />
      <directionalLight position={[4, 5, 4]} intensity={1.4} color="#3987FF" />
      <directionalLight
        position={[-4, -3, -2]}
        intensity={1.1}
        color="#8B5CF6"
      />
      <pointLight position={[-2.5, 2, 2]} intensity={1.8} color="#00D4FF" />
      <OrbCore isHovered={isHovered} />
    </Canvas>
  );
}
