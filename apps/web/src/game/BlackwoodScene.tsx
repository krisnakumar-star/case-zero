
import { Canvas } from "@react-three/fiber";
import { Environment } from "@react-three/drei";
import * as THREE from "three";

function Mansion() {
  return (
    <group position={[0, 0, -8]}>
      {/* Main building */}
      <mesh position={[0, 2.5, 0]} castShadow receiveShadow>
        <boxGeometry args={[9, 5, 5]} />
        <meshStandardMaterial color="#252a30" roughness={0.9} />
      </mesh>

      {/* Roof */}
      <mesh position={[0, 5.7, 0]} rotation={[0, Math.PI / 4, 0]}>
        <coneGeometry args={[6.7, 2.6, 4]} />
        <meshStandardMaterial color="#10151d" roughness={1} />
      </mesh>

      {/* Entrance */}
      <mesh position={[0, 1.2, 2.53]}>
        <boxGeometry args={[1.6, 2.4, 0.15]} />
        <meshStandardMaterial color="#090c11" />
      </mesh>

      {/* Windows */}
      {[-3, -1, 1, 3].map((x) => (
        <mesh key={x} position={[x, 3, 2.56]}>
          <boxGeometry args={[0.85, 1.35, 0.1]} />
          <meshStandardMaterial
            color="#d3a866"
            emissive="#b87b32"
            emissiveIntensity={0.7}
          />
        </mesh>
      ))}

      {/* Front steps */}
      <mesh position={[0, 0.15, 3.3]} receiveShadow>
        <boxGeometry args={[3, 0.3, 1.5]} />
        <meshStandardMaterial color="#45484a" />
      </mesh>
    </group>
  );
}

function Tree({ position }: { position: [number, number, number] }) {
  return (
    <group position={position}>
      <mesh position={[0, 1, 0]} castShadow>
        <cylinderGeometry args={[0.18, 0.3, 2, 8]} />
        <meshStandardMaterial color="#211b18" />
      </mesh>

      <mesh position={[0, 3, 0]} castShadow>
        <coneGeometry args={[1.4, 4, 8]} />
        <meshStandardMaterial color="#101b19" roughness={1} />
      </mesh>
    </group>
  );
}

function World() {
  return (
    <>
      <color attach="background" args={["#101821"]} />

      <fog attach="fog" args={["#101821", 9, 35]} />

      <ambientLight intensity={0.45} />

      <directionalLight
        position={[8, 12, 5]}
        intensity={1.5}
        color="#a9b9cc"
      />

      <pointLight
        position={[0, 3, -3]}
        intensity={18}
        distance={12}
        color="#e1ad68"
      />

      <mesh
        rotation={[-Math.PI / 2, 0, 0]}
        position={[0, -0.08, 0]}
        receiveShadow
      >
        <planeGeometry args={[100, 100]} />
        <meshStandardMaterial color="#202722" roughness={1} />
      </mesh>

      {/* Entrance pathway */}
      <mesh position={[0, 0, -1]} receiveShadow>
        <boxGeometry args={[3, 0.08, 13]} />
        <meshStandardMaterial color="#383b3a" roughness={1} />
      </mesh>

      <Mansion />

      <Tree position={[-7, 0, -5]} />
      <Tree position={[7, 0, -7]} />
      <Tree position={[-9, 0, 2]} />
      <Tree position={[10, 0, 0]} />

      <Environment preset="night" />
    </>
  );
}

export default function BlackwoodScene() {
  return (
    <Canvas
      shadows={false}
      dpr={1}
      camera={{
        position: [0, 2.5, 10],
        fov: 55,
        near: 0.1,
        far: 100,
      }}
      gl={{
        antialias: true,
        powerPreference: "high-performance",
      }}
      onCreated={({ gl }) => {
        gl.toneMapping = THREE.ACESFilmicToneMapping;
        gl.toneMappingExposure = 1;
      }}
    >
      <World />
    </Canvas>
  );
}

