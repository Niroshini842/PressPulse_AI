'use client'

import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { MeshTransmissionMaterial, Environment } from '@react-three/drei'
import { useRef, Suspense, useMemo } from 'react'
import type { Mesh, Group } from 'three'
import * as THREE from 'three'

const cinematicEase = (t: number) => 1 - Math.pow(1 - t, 4)

// Soft floating silk ribbon - haute couture inspired
function SilkRibbon({
  position,
  scale = 1,
  speed = 0.15,
  color = '#1a1a1f',
  opacity = 0.6
}: {
  position: [number, number, number]
  scale?: number
  speed?: number
  color?: string
  opacity?: number
}) {
  const meshRef = useRef<Mesh>(null)
  const time = useRef(Math.random() * 100)
  
  const geometry = useMemo(() => {
    const curve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(-3, 0, 0),
      new THREE.Vector3(-1.5, 0.8, 0.3),
      new THREE.Vector3(0, 0.2, 0),
      new THREE.Vector3(1.5, -0.4, -0.2),
      new THREE.Vector3(3, 0.3, 0.1),
    ])
    
    const shape = new THREE.Shape()
    shape.moveTo(0, -0.08)
    shape.bezierCurveTo(0.12, -0.08, 0.12, 0.08, 0, 0.08)
    shape.bezierCurveTo(-0.12, 0.08, -0.12, -0.08, 0, -0.08)
    
    return new THREE.ExtrudeGeometry(shape, {
      steps: 120,
      bevelEnabled: false,
      extrudePath: curve,
    })
  }, [])
  
  useFrame((state) => {
    if (meshRef.current) {
      time.current += 0.008
      meshRef.current.rotation.y = Math.sin(time.current * speed) * 0.08
      meshRef.current.rotation.z = Math.cos(time.current * speed * 0.7) * 0.04
      meshRef.current.position.y = position[1] + Math.sin(time.current * speed * 1.2) * 0.08
    }
  })
  
  return (
    <mesh ref={meshRef} geometry={geometry} position={position} scale={scale}>
      <meshPhysicalMaterial
        color={color}
        metalness={0.1}
        roughness={0.8}
        transparent
        opacity={opacity}
        side={THREE.DoubleSide}
        envMapIntensity={0.3}
      />
    </mesh>
  )
}

// Minimal gold accent ring - like fine jewelry
function GoldAccent({
  position,
  rotation,
  scale = 1,
  speed = 0.2
}: {
  position: [number, number, number]
  rotation?: [number, number, number]
  scale?: number
  speed?: number
}) {
  const meshRef = useRef<Mesh>(null)
  const time = useRef(Math.random() * 100)
  
  useFrame(() => {
    if (meshRef.current) {
      time.current += 0.006
      meshRef.current.rotation.x += speed * 0.001
      meshRef.current.position.y = position[1] + Math.sin(time.current * speed) * 0.06
    }
  })
  
  return (
    <mesh 
      ref={meshRef} 
      position={position} 
      rotation={rotation || [Math.PI / 3, 0, Math.PI / 6]} 
      scale={scale}
    >
      <torusGeometry args={[1, 0.012, 32, 128]} />
      <meshPhysicalMaterial
        color="#c9a96a"
        metalness={1}
        roughness={0.15}
        envMapIntensity={1.5}
        clearcoat={0.5}
        clearcoatRoughness={0.1}
      />
    </mesh>
  )
}

// Ethereal glass orb - like a perfume bottle detail
function GlassOrb({
  position,
  scale = 1,
  speed = 0.25
}: {
  position: [number, number, number]
  scale?: number
  speed?: number
}) {
  const meshRef = useRef<Mesh>(null)
  const time = useRef(Math.random() * 100)
  
  useFrame(() => {
    if (meshRef.current) {
      time.current += 0.005
      meshRef.current.position.y = position[1] + Math.sin(time.current * speed) * 0.1
      meshRef.current.position.x = position[0] + Math.cos(time.current * speed * 0.6) * 0.04
    }
  })
  
  return (
    <mesh ref={meshRef} position={position} scale={scale}>
      <sphereGeometry args={[1, 64, 64]} />
      <MeshTransmissionMaterial
        backside
        samples={8}
        thickness={0.4}
        chromaticAberration={0.015}
        anisotropy={0.05}
        distortion={0.05}
        distortionScale={0.1}
        temporalDistortion={0.05}
        iridescence={0.6}
        iridescenceIOR={1}
        iridescenceThicknessRange={[100, 800]}
        color="#f8f6f3"
        transmission={0.97}
        roughness={0.02}
        ior={1.45}
        envMapIntensity={0.4}
      />
    </mesh>
  )
}

// Subtle floating particles - like dust in sunlight
function AmbientParticles({ count = 30 }: { count?: number }) {
  const pointsRef = useRef<THREE.Points>(null)
  
  const positions = useMemo(() => {
    const pos = new Float32Array(count * 3)
    for (let i = 0; i < count; i++) {
      pos[i * 3] = (Math.random() - 0.5) * 16
      pos[i * 3 + 1] = (Math.random() - 0.5) * 10
      pos[i * 3 + 2] = (Math.random() - 0.5) * 8 - 2
    }
    return pos
  }, [count])
  
  const sizes = useMemo(() => {
    const s = new Float32Array(count)
    for (let i = 0; i < count; i++) {
      s[i] = Math.random() * 0.015 + 0.005
    }
    return s
  }, [count])
  
  useFrame((state) => {
    if (pointsRef.current) {
      const positions = pointsRef.current.geometry.attributes.position.array as Float32Array
      for (let i = 0; i < count; i++) {
        positions[i * 3 + 1] += Math.sin(state.clock.elapsedTime * 0.1 + i) * 0.0008
      }
      pointsRef.current.geometry.attributes.position.needsUpdate = true
    }
  })
  
  return (
    <points ref={pointsRef}>
      <bufferGeometry>
        <bufferAttribute
          attach="attributes-position"
          count={count}
          array={positions}
          itemSize={3}
        />
      </bufferGeometry>
      <pointsMaterial
        size={0.03}
        color="#d4c5a9"
        transparent
        opacity={0.25}
        sizeAttenuation
      />
    </points>
  )
}

// Flowing thread - like golden embroidery
function GoldenThread({
  points,
  speed = 0.2
}: {
  points: [number, number, number][]
  speed?: number
}) {
  const groupRef = useRef<Group>(null)
  const time = useRef(Math.random() * 100)
  
  const curve = useMemo(() => {
    return new THREE.CatmullRomCurve3(
      points.map(p => new THREE.Vector3(...p))
    )
  }, [points])
  
  const tubeGeometry = useMemo(() => {
    return new THREE.TubeGeometry(curve, 80, 0.004, 8, false)
  }, [curve])
  
  useFrame(() => {
    if (groupRef.current) {
      time.current += 0.004
      groupRef.current.rotation.y = Math.sin(time.current * speed) * 0.03
      groupRef.current.position.y = Math.sin(time.current * speed * 1.3) * 0.05
    }
  })
  
  return (
    <group ref={groupRef}>
      <mesh geometry={tubeGeometry}>
        <meshPhysicalMaterial
          color="#c9a96a"
          metalness={1}
          roughness={0.2}
          envMapIntensity={1}
        />
      </mesh>
    </group>
  )
}

// Subtle parallax response
function ParallaxGroup({ children }: { children: React.ReactNode }) {
  const groupRef = useRef<Group>(null)
  const { pointer } = useThree()
  const targetRotation = useRef({ x: 0, y: 0 })
  
  useFrame(() => {
    if (groupRef.current) {
      targetRotation.current.y = pointer.x * 0.06
      targetRotation.current.x = pointer.y * 0.03
      
      groupRef.current.rotation.y += (targetRotation.current.y - groupRef.current.rotation.y) * 0.02
      groupRef.current.rotation.x += (targetRotation.current.x - groupRef.current.rotation.x) * 0.02
    }
  })
  
  return <group ref={groupRef}>{children}</group>
}

function Scene() {
  return (
    <>
      {/* Soft, sophisticated lighting */}
      <ambientLight intensity={0.4} color="#f5f3ef" />
      <directionalLight 
        position={[8, 12, 8]} 
        intensity={0.5} 
        color="#fffaf0"
      />
      <pointLight 
        position={[-6, 4, -4]} 
        intensity={0.15} 
        color="#d4c5a9"
        decay={2}
        distance={20}
      />
      <pointLight 
        position={[6, -3, 3]} 
        intensity={0.1} 
        color="#f5f3ef"
        decay={2}
        distance={15}
      />
      
      {/* Soft studio environment */}
      <Environment preset="studio" environmentIntensity={0.4} />
      
      <ParallaxGroup>
        {/* Main glass orb - elegant focal point */}
        <GlassOrb position={[3.2, 0.3, -0.5]} scale={0.65} speed={0.2} />
        
        {/* Secondary orbs for depth */}
        <GlassOrb position={[-3.8, 0.8, -2.5]} scale={0.35} speed={0.25} />
        <GlassOrb position={[4.5, -1.2, -1.8]} scale={0.22} speed={0.3} />
        <GlassOrb position={[0.5, 2.2, -3]} scale={0.18} speed={0.22} />
        
        {/* Silk ribbons - floating fabric */}
        <SilkRibbon 
          position={[-2.5, -0.5, -2]} 
          scale={0.5} 
          speed={0.12}
          color="#1a1a1f"
          opacity={0.4}
        />
        <SilkRibbon 
          position={[2.8, 1.8, -3.5]} 
          scale={0.35} 
          speed={0.1}
          color="#252528"
          opacity={0.3}
        />
        
        {/* Gold accents - jewelry-inspired */}
        <GoldAccent 
          position={[2.2, -0.8, -1]} 
          scale={0.5} 
          speed={0.15}
          rotation={[Math.PI / 4, 0, 0]}
        />
        <GoldAccent 
          position={[-3.2, 1.2, -1.5]} 
          scale={0.7} 
          speed={0.12}
          rotation={[Math.PI / 3, Math.PI / 6, 0]}
        />
        <GoldAccent 
          position={[4.2, 1.6, -2]} 
          scale={0.35} 
          speed={0.18}
          rotation={[Math.PI / 2, 0, Math.PI / 4]}
        />
        
        {/* Golden threads - embroidery detail */}
        <GoldenThread
          points={[
            [-4.5, 1.8, -1.5],
            [-3.2, 1.3, -1],
            [-2, 1.6, -0.8],
          ]}
          speed={0.18}
        />
        <GoldenThread
          points={[
            [3.5, -1.8, -0.8],
            [4.5, -1.4, -0.4],
            [5.5, -1.6, 0],
          ]}
          speed={0.22}
        />
        
        {/* Ambient particles */}
        <AmbientParticles count={25} />
      </ParallaxGroup>
    </>
  )
}

export function HeroScene() {
  return (
    <div className="absolute inset-0 z-0">
      <Canvas
        camera={{ position: [0, 0, 9], fov: 40 }}
        dpr={[1, 1.5]}
        gl={{ 
          antialias: true, 
          alpha: true,
          powerPreference: 'high-performance'
        }}
      >
        <Suspense fallback={null}>
          <Scene />
        </Suspense>
      </Canvas>
      
      {/* Elegant gradient overlays */}
      <div className="absolute inset-0 bg-gradient-to-b from-background/95 via-background/20 to-background/90 pointer-events-none" />
      <div className="absolute inset-0 bg-gradient-to-r from-background/70 via-transparent to-background/50 pointer-events-none" />
      
      {/* Soft vignette */}
      <div className="absolute inset-0 pointer-events-none" style={{
        background: 'radial-gradient(ellipse 120% 100% at 50% 50%, transparent 40%, rgba(10,10,12,0.35) 100%)'
      }} />
    </div>
  )
}
