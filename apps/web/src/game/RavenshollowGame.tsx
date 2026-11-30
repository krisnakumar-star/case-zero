import { Component, Suspense, useEffect, useMemo, useRef, useState, type ErrorInfo, type ReactNode } from "react";
import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { useGLTF, useProgress } from "@react-three/drei";
import * as THREE from "three";

type GameProps = { onExit: () => void };
type Evidence = { id: string; title: string; position: [number, number, number]; color: string };

const PATHS = {
  exterior: "/models/environment/estate_exterior.glb",
  interior: "/models/environment/mansion_interior.glb",
  accessories: "/models/furniture/desk_accessories.glb",
  chair: "/models/furniture/dining_chair.glb",
  diningTable: "/models/furniture/dining_table.glb",
  clock: "/models/furniture/grandfather_clock.glb",
  investigationTable: "/models/furniture/investigation_table.glb",
  desk: "/models/furniture/library_desk.glb",
  fireplace: "/models/furniture/library_fireplace.glb",
  sideTable: "/models/furniture/library_side_table.glb",
  bookshelf: "/models/furniture/secret_bookshelf.glb",
  armchair: "/models/furniture/victorian_armchair.glb",
} as const;

const EVIDENCE: Evidence[] = [
  { id: "E01", title: "Stopped pocket watch", position: [-1.1, 1.3, 1.6], color: "#d8b878" },
  { id: "E02", title: "Broken wine glass", position: [1.4, 0.65, 0.8], color: "#a55c52" },
  { id: "E03", title: "Torn invitation", position: [-18.5, 1.82, 1], color: "#d6c59d" },
  { id: "E04", title: "Hidden archive key", position: [-18, 1.15, -11.3], color: "#d8b878" },
  { id: "E05", title: "Generator log", position: [18.2, 1.2, -17], color: "#c2aa7c" },
  { id: "E06", title: "Muddy footprints", position: [0.8, 0.62, 4.2], color: "#88735a" },
  { id: "E07", title: "Burnt document", position: [-18.3, 1.2, -17.2], color: "#9a6d4d" },
  { id: "E08", title: "Clara photograph", position: [-19.4, 1.15, -16.9], color: "#b7b7a8" },
  { id: "E09", title: "Wax-cylinder recording", position: [-16.7, 1.15, -16.8], color: "#b09162" },
  { id: "E10", title: "Eleanor diary page", position: [-19, 1.1, 1.7], color: "#d6c59d" },
  { id: "E11", title: "Victor financial document", position: [18.3, 1.1, 0], color: "#d6c59d" },
  { id: "E12", title: "Margaret key ring", position: [1.2, 1.1, -1.2], color: "#d8b878" },
  { id: "E13", title: "Telephone record", position: [19.2, 1.1, 1.2], color: "#d6c59d" },
  { id: "E14", title: "Bookshelf dust pattern", position: [-16.9, 1.3, -6.7], color: "#b6a487" },
  { id: "E15", title: "Blackout diagram", position: [-18.2, 1.1, -18.1], color: "#d6c59d" },
  { id: "E16", title: "Samuel interview transcript", position: [-17.2, 1.1, -17.5], color: "#d6c59d" },
  { id: "E17", title: "Original archive ledger", position: [-17.5, 1.2, -19], color: "#7f573b" },
  { id: "E18", title: "Alexander message", position: [-18.8, 1.1, -18.5], color: "#d6c59d" },
];

function useModel(path: string) {
  return useGLTF(path).scene;
}

function WorldAssets({ inside, passageOpen }: { inside: boolean; passageOpen: boolean }) {
  const exterior = useModel(PATHS.exterior);
  const interior = useModel(PATHS.interior);
  const accessories = useModel(PATHS.accessories);
  const chair = useModel(PATHS.chair);
  const diningTable = useModel(PATHS.diningTable);
  const clock = useModel(PATHS.clock);
  const investigationTable = useModel(PATHS.investigationTable);
  const desk = useModel(PATHS.desk);
  const fireplace = useModel(PATHS.fireplace);
  const sideTable = useModel(PATHS.sideTable);
  const bookshelf = useModel(PATHS.bookshelf);
  const armchair = useModel(PATHS.armchair);
  const collisionMeshes = useMemo(() => {
    const colliders: THREE.Mesh[] = [];
    [exterior, interior].forEach((scene) => scene.traverse((object) => {
      if (object instanceof THREE.Mesh && object.geometry) colliders.push(object);
    }));
    return colliders;
  }, [exterior, interior]);
  const shelfPivot = useRef<THREE.Group>(null);
  useFrame((_, dt) => {
    if (shelfPivot.current) shelfPivot.current.rotation.y = THREE.MathUtils.damp(shelfPivot.current.rotation.y, Math.PI + (passageOpen ? Math.PI / 2 : 0), 3.2, dt);
  });

  useEffect(() => {
    exterior.traverse((object) => {
      if (object.name === "Great Doors" || /^Door (Plank|Red Glow|Ring|Seam|Strap)/.test(object.name)) object.visible = false;
    });
    interior.traverse((object) => {
      if (object.name.startsWith("Archive evidence table")) object.visible = false;
    });
    [...collisionMeshes].forEach((mesh) => {
      mesh.updateWorldMatrix(true, false);
      mesh.userData.czCollision = true;
    });
  }, [collisionMeshes, exterior, interior]);

  return (
    <>
      <primitive object={exterior} visible={!inside} />
      <primitive object={interior} visible={inside} />
      {/* Furniture locations follow the named room centers in the exported interior GLB. */}
      <primitive object={desk} position={[-18, 0.55, 1.2]} rotation={[0, Math.PI, 0]} />
      <primitive object={accessories} position={[-18, 1.72, 1.2]} />
      <primitive object={fireplace} position={[-23.7, 0.55, 0]} rotation={[0, Math.PI / 2, 0]} />
      <primitive object={armchair} position={[-18, 0.55, 3.5]} rotation={[0, Math.PI, 0]} />
      <primitive object={sideTable} position={[-16.9, 0.55, 3.1]} />
      <group ref={shelfPivot} position={[-16.88, 0.55, -6.97]} rotation={[0, Math.PI, 0]}>
        <primitive object={bookshelf} />
      </group>
      <primitive object={diningTable} position={[18, 0.55, 0]} />
      {Array.from({ length: 6 }, (_, i) => {
        const angle = (i / 6) * Math.PI * 2;
        return <primitive key={i} object={chair.clone(true)} position={[18 + Math.cos(angle) * 1.8, 0.55, Math.sin(angle) * 1.8]} rotation={[0, -angle + Math.PI / 2, 0]} />;
      })}
      <primitive object={clock} position={[0, 0.55, 5.8]} rotation={[0, Math.PI, 0]} />
      <primitive object={investigationTable} position={[-18, 0.55, -17.4]} />
      <CollisionRegistry meshes={collisionMeshes} />
    </>
  );
}

function CollisionRegistry({ meshes }: { meshes: THREE.Mesh[] }) {
  const { scene } = useThree();
  useEffect(() => {
    // R3F scene userData is the shared runtime registry used by the frame loop.
    // oxlint-disable-next-line react/immutability
    scene.userData.czCollisionMeshes = meshes;
    return () => { delete scene.userData.czCollisionMeshes; };
  }, [meshes, scene]);
  return null;
}

function InteractionEvidence({ onHover, onSelect }: { onHover: (evidence: Evidence | null) => void; onSelect: (evidence: Evidence) => void }) {
  const target = useRef<THREE.Object3D | null>(null);
  const evidenceGroup = useRef<THREE.Group>(null);
  const hoveredId = useRef<string | null>(null);
  const { camera } = useThree();
  const raycaster = useMemo(() => new THREE.Raycaster(), []);
  useFrame(() => {
    // Raycaster is intentionally reused each frame to avoid per-frame allocations.
    // oxlint-disable-next-line react/immutability
    raycaster.setFromCamera(new THREE.Vector2(0, 0), camera);
    // oxlint-disable-next-line react/immutability
    const hits = evidenceGroup.current ? raycaster.intersectObjects(evidenceGroup.current.children, true) : [];
    const hit = hits.find((entry) => entry.object.userData.evidenceId) ?? null;
    target.current = hit?.object ?? null;
    const evidence = hit?.object.userData.evidence as Evidence | undefined;
    if (evidence?.id !== hoveredId.current) {
      hoveredId.current = evidence?.id ?? null;
      onHover(evidence ?? null);
    }
  });
  useEffect(() => {
    const onClick = () => {
      if (document.pointerLockElement && target.current) {
        const evidence = target.current.userData.evidence as Evidence;
        onSelect(evidence);
        document.exitPointerLock();
      }
    };
    window.addEventListener("click", onClick);
    return () => window.removeEventListener("click", onClick);
  }, [onSelect]);
  return <group ref={evidenceGroup}>
    {EVIDENCE.map((item) => <mesh key={item.id} position={item.position} userData={{ evidenceId: item.id, evidence: item }}>
      <sphereGeometry args={[0.075, 8, 8]} />
      <meshBasicMaterial color={item.color} />
    </mesh>)}
  </group>;
}

function InspectionCard({ evidence, onClose }: { evidence: Evidence; onClose: () => void }) {
  return <div className="cz-inspection" onClick={(event) => event.stopPropagation()}>
    <button onClick={onClose} aria-label="Close evidence inspection">×</button>
    <span>{evidence.id} / EVIDENCE</span>
    <strong>{evidence.title}</strong>
    <small>Recorded in the case file.</small>
  </div>;
}

function FirstPersonMovement({ onRoomChange }: { onRoomChange: (inside: boolean) => void }) {
  const { camera, scene } = useThree();
  const keys = useRef<Record<string, boolean>>({});
  const inside = useRef(false);

  useEffect(() => {
    camera.position.set(0, 1.72, 20);
    camera.rotation.order = "YXZ";
    camera.lookAt(0, 1.72, 0);

    const down = (event: KeyboardEvent) => {
      const movementKeys = ["KeyW", "KeyA", "KeyS", "KeyD", "ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight"];
      if (movementKeys.includes(event.code)) event.preventDefault();
      keys.current[event.code] = true;
      if (event.code === "KeyF" && !event.repeat) {
        scene.userData.czFlashlight = !scene.userData.czFlashlight;
      }
    };
    const up = (event: KeyboardEvent) => { keys.current[event.code] = false; };
    const clear = () => { keys.current = {}; };
    const look = (event: MouseEvent) => {
      if (document.pointerLockElement !== document.querySelector(".cz-game canvas")) return;
      camera.rotation.y -= event.movementX * 0.002;
      camera.rotation.x -= event.movementY * 0.002;
      camera.rotation.x = THREE.MathUtils.clamp(camera.rotation.x, -Math.PI / 2 + 0.02, Math.PI / 2 - 0.02);
    };
    const pointerLockChanged = () => { if (!document.pointerLockElement) clear(); };

    window.addEventListener("keydown", down, { passive: false });
    window.addEventListener("keyup", up);
    window.addEventListener("blur", clear);
    document.addEventListener("mousemove", look);
    document.addEventListener("pointerlockchange", pointerLockChanged);

    // Drive movement from an explicit animation loop instead of relying on
    // the R3F frame callback. This keeps keyboard movement independent of
    // scene render scheduling and makes the camera update deterministic.
    let frame = 0;
    let previousTime = 0;
    const move = (time: number) => {
      const dt = previousTime ? Math.min((time - previousTime) / 1000, 0.05) : 0;
      previousTime = time;

      const forward = Number(keys.current.KeyW || keys.current.ArrowUp) - Number(keys.current.KeyS || keys.current.ArrowDown);
      const side = Number(keys.current.KeyD || keys.current.ArrowRight) - Number(keys.current.KeyA || keys.current.ArrowLeft);
      if (dt > 0 && (forward || side)) {
        const yaw = camera.rotation.y;
        const forwardX = -Math.sin(yaw);
        const forwardZ = -Math.cos(yaw);
        const rightX = Math.cos(yaw);
        const rightZ = -Math.sin(yaw);
        const length = Math.hypot(forward * forwardX + side * rightX, forward * forwardZ + side * rightZ) || 1;
        const sprinting = keys.current.ShiftLeft || keys.current.ShiftRight;
        const distance = (sprinting ? 5.2 : 3.1) * dt;
        camera.position.x += ((forward * forwardX + side * rightX) / length) * distance;
        camera.position.z += ((forward * forwardZ + side * rightZ) / length) * distance;

        const atMainEntrance = Math.abs(camera.position.x) < 4.2 && camera.position.z < -8.2;
        const nowInside = atMainEntrance || (inside.current && camera.position.z < -6.8);
        if (nowInside !== inside.current) {
          inside.current = nowInside;
          onRoomChange(nowInside);
        }
      }
      frame = window.requestAnimationFrame(move);
    };
    frame = window.requestAnimationFrame(move);

    return () => {
      window.cancelAnimationFrame(frame);
      window.removeEventListener("keydown", down);
      window.removeEventListener("keyup", up);
      window.removeEventListener("blur", clear);
      document.removeEventListener("mousemove", look);
      document.removeEventListener("pointerlockchange", pointerLockChanged);
    };
  }, [camera, scene, onRoomChange]);

  return null;
}

function GameScene({ onRoomChange, inside, passageOpen, onHoverEvidence, onSelectEvidence }: { onRoomChange: (inside: boolean) => void; inside: boolean; passageOpen: boolean; onHoverEvidence: (evidence: Evidence | null) => void; onSelectEvidence: (evidence: Evidence) => void }) {
  const { scene } = useThree();
  const flashlight = useRef<THREE.SpotLight>(null);
  useEffect(() => {
    const target = flashlight.current?.target;
    if (!target) return;
    // Three.js light targets need to belong to the scene for world matrices to update.
    // oxlint-disable-next-line react/immutability
    scene.add(target);
    return () => {
      // oxlint-disable-next-line react/immutability
      scene.remove(target);
    };
  }, [scene]);
  useFrame(({ camera }) => {
    if (flashlight.current) flashlight.current.position.copy(camera.position);
    if (flashlight.current) flashlight.current.target.position.copy(camera.position).add(camera.getWorldDirection(new THREE.Vector3()).multiplyScalar(4));
    if (flashlight.current) flashlight.current.visible = Boolean(scene.userData.czFlashlight);
  });
  return <>
    <color attach="background" args={["#10151b"]} />
    <fog attach="fog" args={["#10151b", 24, 95]} />
    <ambientLight intensity={0.28} color="#aab8c9" />
    <hemisphereLight args={["#71839a", "#21150f", 0.35]} />
    <directionalLight position={[8, 15, 8]} intensity={0.55} color="#c7b89d" />
    <spotLight ref={flashlight} intensity={35} distance={24} angle={0.34} penumbra={0.45} color="#e4e0d3" />
    <Suspense fallback={null}><WorldAssets inside={inside} passageOpen={passageOpen} /></Suspense>
    <InteractionEvidence onHover={onHoverEvidence} onSelect={onSelectEvidence} />
    <FirstPersonMovement onRoomChange={onRoomChange} />
  </>;
}

function LoadingScreen() {
  return <div className="cz-loading"><div className="cz-loader" /><p>LOADING RAVENSHOLLOW ESTATE</p><span>PREPARING INVESTIGATION ENVIRONMENT</span></div>;
}

type GameErrorBoundaryProps = { children: ReactNode };
type GameErrorBoundaryState = { error: Error | null };

class GameErrorBoundary extends Component<GameErrorBoundaryProps, GameErrorBoundaryState> {
  state: GameErrorBoundaryState = { error: null };

  static getDerivedStateFromError(error: Error): GameErrorBoundaryState {
    return { error };
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    console.error("CASE ZERO 3D scene failed to render", error, info.componentStack);
  }

  render() {
    if (this.state.error) {
      return <div className="cz-error"><strong>INVESTIGATION SCENE FAILED</strong><p>{this.state.error.message}</p><small>Check the GLB files and browser console for details.</small></div>;
    }
    return this.props.children;
  }
}

export default function RavenshollowGame({ onExit }: GameProps) {
  const { progress, active, errors } = useProgress();
  const [locked, setLocked] = useState(false);
  const [controlsStarted, setControlsStarted] = useState(false);
  const [inside, setInside] = useState(false);
  const [passageOpen, setPassageOpen] = useState(false);
  const [hoveredEvidence, setHoveredEvidence] = useState<Evidence | null>(null);
  const [selectedEvidence, setSelectedEvidence] = useState<Evidence | null>(null);
  const inspectEvidence = (evidence: Evidence) => {
    setSelectedEvidence(evidence);
    setHoveredEvidence(null);
    if (evidence.id === "E14") setPassageOpen(true);
  };
  const loading = active || (progress < 100 && errors.length === 0);
  const error = errors.length > 0 ? "One or more Ravenshollow GLB models could not be loaded." : null;
  useEffect(() => {
    const onChange = () => setLocked(document.pointerLockElement !== null);
    document.addEventListener("pointerlockchange", onChange);
    return () => document.removeEventListener("pointerlockchange", onChange);
  }, []);
  return <main className="cz-game">
    <GameErrorBoundary>
      <Canvas camera={{ position: [0, 1.72, 20], fov: 72, near: 0.1, far: 250 }} dpr={[1, 1.2]} gl={{ antialias: true, powerPreference: "high-performance" }} onCreated={({ gl }) => { gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 0.9; }}>
        {!error && <GameScene onRoomChange={setInside} inside={inside} passageOpen={passageOpen} onHoverEvidence={setHoveredEvidence} onSelectEvidence={inspectEvidence} />}
      </Canvas>
    </GameErrorBoundary>
    <div className="cz-game-hud"><div className="cz-game-brand"><strong>CASE ZERO</strong><span>CASE 001 · THE LAST GUEST</span></div><button className="cz-exit" onClick={onExit}>RETURN TO MENU</button></div>
    <div className="cz-location"><strong>{inside ? "RAVENSHOLLOW ESTATE · INTERIOR" : "RAVENSHOLLOW ESTATE · GROUNDS"}</strong><span>11:47 PM · BLACKOUT: 73 SECONDS</span></div>
    {!error && !loading && !controlsStarted && <button className="cz-start" onClick={() => { setControlsStarted(true); const canvas = document.querySelector(".cz-game canvas") as HTMLCanvasElement | null; canvas?.focus(); try { const lockResult = canvas?.requestPointerLock(); if (lockResult && typeof lockResult.catch === "function") void lockResult.catch(() => setLocked(false)); } catch { setLocked(false); } }}>ENTER THE ESTATE<small>WASD TO MOVE · SHIFT TO SPRINT · F FLASHLIGHT · ESC TO RELEASE MOUSE</small></button>}
    {loading && !error && <LoadingScreen />}{error && <div className="cz-error"><strong>ENVIRONMENT COULD NOT LOAD</strong><p>{error}</p></div>}
    {controlsStarted && <><div className="cz-crosshair" aria-hidden="true"><span /></div><div className="cz-interact-hint">LOOK AT EVIDENCE · CLICK TO INSPECT</div></>}
    {hoveredEvidence && !selectedEvidence && <div className="cz-inspect-prompt">{hoveredEvidence.id} · CLICK TO INSPECT · {hoveredEvidence.title}</div>}
    {selectedEvidence && <InspectionCard evidence={selectedEvidence} onClose={() => setSelectedEvidence(null)} />}
    <style>{`
      .cz-game{position:fixed;inset:0;overflow:hidden;background:#10151b;color:#e8dfd0;font-family:Arial,sans-serif}.cz-game canvas{display:block;width:100%;height:100%}.cz-game-hud{position:absolute;top:0;left:0;right:0;display:flex;justify-content:space-between;align-items:center;padding:24px 34px;background:linear-gradient(#05080bdc,transparent);pointer-events:none}.cz-game-brand{display:flex;flex-direction:column;gap:7px;letter-spacing:2px}.cz-game-brand strong{font-family:Georgia,serif;font-size:15px;letter-spacing:4px}.cz-game-brand span,.cz-location span{color:#b6a78f;font-size:9px;letter-spacing:2px}.cz-exit{pointer-events:auto;border:1px solid #a78d67;background:#101720d9;color:#e0cba8;padding:12px 16px;font-size:9px;letter-spacing:2px;cursor:pointer}.cz-location{position:absolute;bottom:25px;left:32px;display:flex;flex-direction:column;gap:7px;text-shadow:0 2px 8px #000}.cz-location strong{font-size:10px;letter-spacing:2px}.cz-start{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);border:1px solid #b69a70;background:#101720e8;color:#e5d4b7;padding:19px 28px;cursor:pointer;letter-spacing:2px;font-size:11px}.cz-start small{display:block;margin-top:10px;color:#a9a094;font-size:8px;letter-spacing:1px}.cz-loading,.cz-error{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:12px;background:#0a0f16ed;text-align:center;padding:24px}.cz-loading p,.cz-error strong{color:#e4d4b9;letter-spacing:3px;font-size:12px}.cz-loading span,.cz-error p{color:#a9a094;font-size:11px}.cz-loader{width:28px;height:28px;border:2px solid #62533f;border-top-color:#d0b184;border-radius:50%;animation:cz-spin .8s linear infinite}.cz-crosshair{position:absolute;left:50%;top:50%;width:5px;height:5px;border:1px solid #e7ddca99;border-radius:50%;transform:translate(-50%,-50%);pointer-events:none}.cz-interact-hint,.cz-inspect-prompt{position:absolute;left:50%;top:calc(50% + 19px);transform:translateX(-50%);font-size:8px;letter-spacing:1px;color:#ddd2bd;pointer-events:none;text-shadow:0 1px 5px #000}.cz-inspect-prompt{top:auto;bottom:calc(50% + 20px);padding:8px 12px;background:#101720dd;border:1px solid #a78d6770;white-space:nowrap}.cz-inspection{position:absolute;left:50%;bottom:12%;transform:translateX(-50%);display:grid;gap:10px;min-width:270px;padding:22px 25px;background:#101720ed;border:1px solid #a78d67;color:#eee9df;box-shadow:0 10px 40px #000a}.cz-inspection span{font-size:9px;letter-spacing:2px;color:#c5aa7c}.cz-inspection strong{font:20px Georgia,serif}.cz-inspection small{font-size:10px;color:#aaa}.cz-inspection button{position:absolute;right:8px;top:6px;border:0;background:none;color:#ddd;font-size:20px;cursor:pointer}@keyframes cz-spin{to{transform:rotate(360deg)}}
    `}</style>
  </main>;
}

Object.values(PATHS).forEach((path) => useGLTF.preload(path));
