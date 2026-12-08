"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import * as THREE from "three";
import { ProjectChapterCard, ProjectDetailDialog } from "./ProjectDetails";
import { projects } from "./projectData";

const nodeLayout: Array<[number, number, number]> = [
  [1.3, 2.95, 0.15],
  [3.35, 1.72, -0.35],
  [1.45, 0.5, 0.05],
  [3.5, -0.72, 0.4],
  [1.3, -1.94, -0.2],
  [3.6, -3.16, 0.15],
  [1.45, -4.38, -0.05],
  [3.55, -5.6, 0.2],
  [1.4, -6.82, -0.1],
  [3.6, -8.04, 0.1],
];
const nodePositions = projects.map((_, index) => {
  const [x, y, z] = nodeLayout[index % nodeLayout.length];
  const layoutCycle = Math.floor(index / nodeLayout.length);
  return new THREE.Vector3(x, y - layoutCycle * 1.22 * nodeLayout.length, z);
});

const cardRotationPattern = [
  new THREE.Euler(-0.04, -0.18, -0.035),
  new THREE.Euler(0.04, 0.16, 0.045),
  new THREE.Euler(-0.03, -0.13, -0.025),
  new THREE.Euler(0.035, 0.12, 0.035),
  new THREE.Euler(-0.025, -0.15, -0.03),
  new THREE.Euler(0.03, 0.14, 0.03),
  new THREE.Euler(-0.035, -0.12, -0.025),
  new THREE.Euler(0.03, 0.13, 0.035),
  new THREE.Euler(-0.03, -0.14, -0.03),
  new THREE.Euler(0.035, 0.15, 0.03),
];
const cardRotations = projects.map((_, index) =>
  cardRotationPattern[index % cardRotationPattern.length].clone(),
);

function createProjectTexture(project: (typeof projects)[number], index: number) {
  const surface = document.createElement("canvas");
  surface.width = 1024;
  surface.height = 640;
  const context = surface.getContext("2d");
  if (!context) throw new Error("Canvas 2D context is unavailable");

  context.fillStyle = "#0b1712";
  context.fillRect(0, 0, surface.width, surface.height);

  context.fillStyle = "#caff46";
  context.fillRect(0, 0, surface.width, 8);
  context.font = "600 38px monospace";
  context.fillText(String(index + 1).padStart(2, "0"), 64, 82);

  context.fillStyle = "#91a39a";
  context.textAlign = "right";
  context.font = "600 28px monospace";
  context.fillText(project.phase.toUpperCase(), 960, 78);
  context.textAlign = "left";

  const words = project.shortTitle.split(" ");
  const lines: string[] = [];
  let line = "";
  context.font = "600 68px Arial";
  words.forEach((word) => {
    const candidate = line ? `${line} ${word}` : word;
    if (context.measureText(candidate).width > 860 && line) {
      lines.push(line);
      line = word;
    } else {
      line = candidate;
    }
  });
  if (line) lines.push(line);

  context.fillStyle = "#e9f0eb";
  lines.slice(0, 3).forEach((text, lineIndex) => {
    context.fillText(text, 64, 210 + lineIndex * 72);
  });

  context.strokeStyle = "rgba(233, 240, 235, 0.25)";
  context.beginPath();
  context.moveTo(64, 470);
  context.lineTo(960, 470);
  context.stroke();

  context.fillStyle = "#91a39a";
  context.font = "500 24px monospace";
  context.fillText("INPUT", 64, 522);
  context.fillText("OUTPUT", 620, 522);
  context.fillStyle = "#e9f0eb";
  context.font = "600 28px Arial";
  context.fillText(project.input, 64, 568);
  context.fillText(project.output, 620, 568);
  context.fillStyle = "#ff9f43";
  context.font = "600 34px Arial";
  context.fillText("→", 510, 565);

  const texture = new THREE.CanvasTexture(surface);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.needsUpdate = true;
  return texture;
}

export function ThreeRoadmap() {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const sceneRef = useRef<HTMLDivElement>(null);
  const chapterRefs = useRef<Array<HTMLElement | null>>([]);
  const activeRef = useRef(0);
  const focusedProjectRef = useRef<number | null>(null);
  const [active, setActive] = useState(0);
  const [focusedProject, setFocusedProject] = useState<number | null>(null);
  const [selectedProject, setSelectedProject] = useState<number | null>(null);
  const closeProject = useCallback(() => setSelectedProject(null), []);

  const focusProjectCard = useCallback((
    projectIndex: number,
    behavior: ScrollBehavior = "smooth",
    moveFocus = true,
  ) => {
    const next = Math.max(0, Math.min(projects.length - 1, projectIndex));
    const target = chapterRefs.current[next];
    if (!target) return;

    activeRef.current = next;
    focusedProjectRef.current = next;
    setActive(next);
    setFocusedProject(next);
    if (moveFocus) target.querySelector<HTMLElement>(".chapter-card")?.focus({ preventScroll: true });
    target.scrollIntoView({ behavior, block: "center", inline: "nearest" });
    window.history.replaceState(null, "", `#project-${next + 1}`);
  }, []);

  const selectSceneProject = useCallback((projectIndex: number, behavior: ScrollBehavior = "smooth") => {
    focusProjectCard(projectIndex, behavior, false);
  }, [focusProjectCard]);

  useEffect(() => {
    const match = window.location.hash.match(/^#project-(\d+)$/);
    const projectIndex = match ? Number(match[1]) - 1 : -1;
    if (projectIndex < 0 || projectIndex >= projects.length) return;

    const frame = window.requestAnimationFrame(() => focusProjectCard(projectIndex, "auto"));
    return () => window.cancelAnimationFrame(frame);
  }, [focusProjectCard]);

  useEffect(() => {
    const chapters = chapterRefs.current.filter(Boolean) as HTMLElement[];
    const observer = new IntersectionObserver(
      (entries) => {
        if (!entries.length) return;

        const viewportCenterX = window.innerWidth / 2;
        const viewportCenterY = window.innerHeight / 2;
        const visible = chapters.map((chapter, index) => {
          const rect = chapter.getBoundingClientRect();
          const width = Math.max(0, Math.min(rect.right, window.innerWidth) - Math.max(rect.left, 0));
          const height = Math.max(0, Math.min(rect.bottom, window.innerHeight) - Math.max(rect.top, 0));
          const ratio = rect.width > 0 && rect.height > 0 ? (width * height) / (rect.width * rect.height) : 0;
          const distance = Math.hypot(
            (rect.left + rect.right) / 2 - viewportCenterX,
            (rect.top + rect.bottom) / 2 - viewportCenterY,
          );
          return { index, ratio, distance };
        }).filter((chapter) => chapter.ratio > 0);

        if (!visible.length) return;

        const focused = visible.find((chapter) =>
          chapter.index === focusedProjectRef.current && chapter.ratio >= 0.18,
        );
        const next = focused?.index ?? visible.sort((a, b) =>
          b.ratio - a.ratio || a.distance - b.distance || a.index - b.index,
        )[0].index;

        if (!focused && focusedProjectRef.current !== null) {
          focusedProjectRef.current = null;
          setFocusedProject(null);
        }
        activeRef.current = next;
        setActive(next);
      },
      { threshold: [0, 0.18, 0.3, 0.55, 0.75], rootMargin: "-12% 0px -22%" },
    );

    chapters.forEach((chapter) => observer.observe(chapter));
    return () => observer.disconnect();
  }, []);

  useEffect(() => {
    const canvas = canvasRef.current;
    const container = sceneRef.current;
    if (!canvas || !container) return;

    const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const compact = window.innerWidth < 760;
    let renderer: THREE.WebGLRenderer;

    try {
      renderer = new THREE.WebGLRenderer({
        canvas,
        alpha: true,
        antialias: !compact,
        powerPreference: "high-performance",
      });
    } catch {
      container.classList.add("webgl-fallback");
      return;
    }

    renderer.setPixelRatio(Math.min(window.devicePixelRatio, compact ? 1.25 : 1.75));
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.setClearColor(0x07100d, 0);

    const scene = new THREE.Scene();
    scene.fog = new THREE.FogExp2(0x07100d, 0.055);

    const camera = new THREE.PerspectiveCamera(42, 1, 0.1, 100);
    camera.position.set(0, 0, compact ? 13.3 : 10.2);

    const world = new THREE.Group();
    world.rotation.set(-0.05, -0.16, -0.04);
    world.scale.setScalar(compact ? 0.58 : 0.68);
    scene.add(world);

    const cardWidth = compact ? 2.05 : 2.4;
    const cardHeight = compact ? 1.28 : 1.5;
    const cardGeometry = new THREE.PlaneGeometry(cardWidth, cardHeight);
    const cardHitGeometry = new THREE.PlaneGeometry(cardWidth + 0.38, cardHeight + 0.3);
    const cardFrameGeometry = new THREE.EdgesGeometry(cardGeometry);
    const cardBackGeometry = new THREE.BoxGeometry(cardWidth, cardHeight, 0.06);
    const portGeometry = new THREE.BoxGeometry(0.11, 0.11, 0.08);
    const cardHitMaterial = new THREE.MeshBasicMaterial({
      transparent: true,
      opacity: 0,
      side: THREE.DoubleSide,
      depthWrite: false,
    });
    const cardFaces: THREE.Mesh[] = [];
    const cards: Array<{
      group: THREE.Group;
      material: THREE.MeshBasicMaterial;
      frameMaterial: THREE.LineBasicMaterial;
      backMaterial: THREE.MeshBasicMaterial;
      portMaterial: THREE.MeshBasicMaterial;
      texture: THREE.CanvasTexture;
      basePosition: THREE.Vector3;
      baseRotation: THREE.Euler;
    }> = [];

    nodePositions.forEach((position, index) => {
      const group = new THREE.Group();
      group.position.copy(position);
      group.rotation.copy(cardRotations[index]);

      const texture = createProjectTexture(projects[index], index);
      texture.anisotropy = renderer.capabilities.getMaxAnisotropy();
      const material = new THREE.MeshBasicMaterial({
        map: texture,
        transparent: true,
        opacity: index === 0 ? 1 : 0.58,
        side: THREE.DoubleSide,
      });
      const face = new THREE.Mesh(cardGeometry, material);
      face.position.z = 0.045;
      face.userData.projectIndex = index;

      const hitArea = new THREE.Mesh(cardHitGeometry, cardHitMaterial);
      hitArea.position.z = 0.09;
      hitArea.userData.projectIndex = index;
      cardFaces.push(hitArea);

      const frameMaterial = new THREE.LineBasicMaterial({
        color: 0xcaff46,
        transparent: true,
        opacity: index === 0 ? 0.95 : 0.28,
      });
      const frame = new THREE.LineSegments(cardFrameGeometry, frameMaterial);
      frame.position.z = 0.075;

      const backMaterial = new THREE.MeshBasicMaterial({
        color: 0x07100d,
        transparent: true,
        opacity: 0.9,
      });
      const backing = new THREE.Mesh(cardBackGeometry, backMaterial);

      const portMaterial = new THREE.MeshBasicMaterial({
        color: index === 0 ? 0xff9f43 : 0xcaff46,
        transparent: true,
        opacity: index === 0 ? 1 : 0.6,
      });
      const inputPort = new THREE.Mesh(portGeometry, portMaterial);
      inputPort.position.set(-cardWidth / 2 - 0.055, 0, 0.08);
      const outputPort = new THREE.Mesh(portGeometry, portMaterial);
      outputPort.position.set(cardWidth / 2 + 0.055, 0, 0.08);

      group.add(backing, face, frame, inputPort, outputPort, hitArea);
      world.add(group);
      cards.push({
        group,
        material,
        frameMaterial,
        backMaterial,
        portMaterial,
        texture,
        basePosition: position.clone(),
        baseRotation: cardRotations[index].clone(),
      });
    });

    let pointerX = 0;
    let pointerY = 0;
    let hoveredProject: number | null = null;
    let wheelAccumulator = 0;
    let wheelDirection = 0;
    let lastWheelStep = 0;
    const raycaster = new THREE.Raycaster();
    const pointer = new THREE.Vector2();

    const projectAtPointer = (event: PointerEvent) => {
      const bounds = canvas.getBoundingClientRect();
      pointer.set(
        ((event.clientX - bounds.left) / bounds.width) * 2 - 1,
        -((event.clientY - bounds.top) / bounds.height) * 2 + 1,
      );
      raycaster.setFromCamera(pointer, camera);
      const intersection = raycaster.intersectObjects(cardFaces, false)[0];
      return typeof intersection?.object.userData.projectIndex === "number"
        ? Number(intersection.object.userData.projectIndex)
        : null;
    };

    const onPointerMove = (event: PointerEvent) => {
      pointerX = event.clientX / window.innerWidth - 0.5;
      pointerY = event.clientY / window.innerHeight - 0.5;
    };
    const onCanvasPointerMove = (event: PointerEvent) => {
      hoveredProject = projectAtPointer(event);
      canvas.style.cursor = hoveredProject === null ? "default" : "pointer";
    };
    const onCanvasPointerLeave = () => {
      hoveredProject = null;
      canvas.style.cursor = "default";
    };
    const onCanvasClick = (event: PointerEvent) => {
      const projectIndex = projectAtPointer(event);
      if (projectIndex === null) return;

      focusProjectCard(projectIndex, reduceMotion ? "auto" : "smooth");
    };
    const onCanvasWheel = (event: WheelEvent) => {
      const current = activeRef.current;
      const direction = Math.sign(event.deltaY);
      const canMove = direction > 0 ? current < projects.length - 1 : current > 0;
      if (!direction || !canMove) return;

      event.preventDefault();
      if (direction !== wheelDirection) {
        wheelAccumulator = 0;
        wheelDirection = direction;
      }
      wheelAccumulator += event.deltaY;
      const now = window.performance.now();
      if (Math.abs(wheelAccumulator) < 32 || now - lastWheelStep < 220) return;

      selectSceneProject(current + direction, reduceMotion ? "auto" : "smooth");
      wheelAccumulator = 0;
      lastWheelStep = now;
    };

    const resize = () => {
      const { width, height } = container.getBoundingClientRect();
      renderer.setSize(width, height, false);
      camera.aspect = width / Math.max(height, 1);
      camera.updateProjectionMatrix();
    };

    const resizeObserver = new ResizeObserver(resize);
    resizeObserver.observe(container);
    window.addEventListener("pointermove", onPointerMove, { passive: true });
    canvas.addEventListener("pointermove", onCanvasPointerMove, { passive: true });
    canvas.addEventListener("pointerleave", onCanvasPointerLeave);
    canvas.addEventListener("click", onCanvasClick);
    canvas.addEventListener("wheel", onCanvasWheel, { passive: false });
    resize();

    const timer = new THREE.Timer();
    timer.connect(document);
    let frame = 0;
    const renderFrame = () => {
      timer.update();
      const elapsed = timer.getElapsed();
      const current = activeRef.current;

      world.rotation.y += ((compact ? -0.05 : -0.12) + pointerX * 0.12 - world.rotation.y) * 0.025;
      world.rotation.x += (-pointerY * 0.08 - world.rotation.x) * 0.025;
      world.position.x += ((compact ? -0.05 : 0.28) - nodePositions[current].x * 0.025 - world.position.x) * 0.018;
      world.position.y += (-nodePositions[current].y * 0.78 - world.position.y) * 0.018;
      cards.forEach(({ group, material, frameMaterial, portMaterial, basePosition, baseRotation }, index) => {
        const selected = index === current;
        const hovered = index === hoveredProject;
        const targetScale = hovered ? (selected ? 1.2 : 1.08) : selected ? 1.12 : 0.9;
        group.scale.lerp(new THREE.Vector3(targetScale, targetScale, targetScale), 0.07);
        group.position.y = basePosition.y + Math.sin(elapsed * 0.55 + index * 1.3) * 0.045;
        group.position.z += (basePosition.z + (hovered ? 0.28 : 0) - group.position.z) * 0.12;
        group.rotation.x +=
          (baseRotation.x - pointerY * 0.035 - group.rotation.x) * 0.035;
        group.rotation.y +=
          (baseRotation.y + pointerX * 0.05 + Math.sin(elapsed * 0.35 + index) * 0.018 + (hovered ? -0.055 : 0) - group.rotation.y) * 0.055;
        group.rotation.z = baseRotation.z + Math.sin(elapsed * 0.42 + index) * 0.008;
        material.opacity += ((selected || hovered ? 1 : 0.58) - material.opacity) * 0.1;
        frameMaterial.opacity += ((selected || hovered ? 0.95 : 0.28) - frameMaterial.opacity) * 0.1;
        portMaterial.opacity += ((selected || hovered ? 1 : 0.6) - portMaterial.opacity) * 0.1;
      });

      renderer.render(scene, camera);
      if (!reduceMotion) frame = window.requestAnimationFrame(renderFrame);
    };

    renderFrame();

    return () => {
      window.cancelAnimationFrame(frame);
      window.removeEventListener("pointermove", onPointerMove);
      canvas.removeEventListener("pointermove", onCanvasPointerMove);
      canvas.removeEventListener("pointerleave", onCanvasPointerLeave);
      canvas.removeEventListener("click", onCanvasClick);
      canvas.removeEventListener("wheel", onCanvasWheel);
      resizeObserver.disconnect();
      cardGeometry.dispose();
      cardHitGeometry.dispose();
      cardHitMaterial.dispose();
      cardFrameGeometry.dispose();
      cardBackGeometry.dispose();
      portGeometry.dispose();
      timer.dispose();
      cards.forEach(({ material, frameMaterial, backMaterial, portMaterial, texture }) => {
        material.dispose();
        frameMaterial.dispose();
        backMaterial.dispose();
        portMaterial.dispose();
        texture.dispose();
      });
      renderer.dispose();
    };
  }, [focusProjectCard, selectSceneProject]);

  return (
    <section className="roadmap-world" id="top">
      <div className="roadmap-scene" ref={sceneRef}>
        <canvas ref={canvasRef} aria-hidden="true" />
        <div className="scene-hud">
          <p>PROJECT INDEX</p>
          <strong>{String(active + 1).padStart(2, "0")} / {String(projects.length).padStart(2, "0")}</strong>
          <span>{projects[active].phase}</span>
          <small>Scroll projects</small>
          <div className="scene-project-controls" aria-label="Browse the 3D project roadmap">
            <button
              type="button"
              aria-label="Previous project"
              disabled={active === 0}
              onClick={() => selectSceneProject(active - 1)}
            >
              ↑
            </button>
            <button
              type="button"
              aria-label="Next project"
              disabled={active === projects.length - 1}
              onClick={() => selectSceneProject(active + 1)}
            >
              ↓
            </button>
          </div>
        </div>
      </div>

      <div className="roadmap-content">
        <section className="hero" aria-labelledby="hero-title">
          <div className="hero-meta">
            <span>Software Engineer</span>
            <span>Based in Germany</span>
          </div>
          <h1 id="hero-title">
            Nandini
            <em>Mehta.</em>
          </h1>
          <div className="hero-actions">
            <a className="primary-action" href="#roadmap">Enter project roadmap <span aria-hidden="true">↓</span></a>
            <a
              className="portfolio-pdf-action"
              href="/Nandini_Mehta_Portfolio.pdf"
              target="_blank"
              rel="noreferrer"
            >
              View portfolio PDF <span aria-hidden="true">↗</span>
            </a>
          </div>
          <div className="scroll-cue" aria-hidden="true"><span /> Scroll to navigate</div>
        </section>

        <section className="project-chapters" id="roadmap" aria-label="Project portfolio">
          {projects.map((project, index) => (
            <article
              className={`project-chapter${focusedProject === index ? " is-focused" : ""}`}
              key={project.phase}
              id={`project-${index + 1}`}
              data-step={index}
              ref={(element) => { chapterRefs.current[index] = element; }}
            >
              <ProjectChapterCard project={project} index={index} onOpen={setSelectedProject} />
            </article>
          ))}
        </section>
      </div>
      {selectedProject !== null && (
        <ProjectDetailDialog
          index={selectedProject}
          project={projects[selectedProject]}
          total={projects.length}
          onClose={closeProject}
        />
      )}
    </section>
  );
}
