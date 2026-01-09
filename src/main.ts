/**
 * @fileoverview Main entry point for the "Touch Realtime Image" Frontend.
 * 
 * Responsibilities:
 * 1. Initialize Three.js (WebGLRenderer).
 * 2. Handle Touch/Pointer Input.
 * 3. Manage "Fluid" (Nuru-Nuru) Motion Physics applied to FRAME INDEX (Flipbook).
 * 4. Load Assets and swap textures dynamically.
 */
import './style.css';
import { Pane } from 'tweakpane';
import { WebGLRenderer, Scene, Color, PerspectiveCamera, TextureLoader, PlaneGeometry, MeshBasicMaterial, Mesh, Texture } from 'three';

console.log('Initializing Flipbook Prototype...');

// --- configuration ---
const CONFIG = {
    imageCount: 30, // More frames for flipbook
    physics: {
        tension: 80, // Snappier response
        friction: 6,  // Loose friction for "guing-guing" spin
        mass: 1
    },
    sensitivity: 15.0, // Extremely high sensitivity for "gentle touch"
    autoPlaySpeed: 20.0
};

// --- Tweakpane ---
const pane = new Pane({ title: 'Flipbook Config' });
pane.addBinding(CONFIG, 'imageCount', { min: 2, max: 100, step: 1 });
pane.addBinding(CONFIG, 'sensitivity', { min: 1.0, max: 50.0 }); // Extended range
pane.addBinding(CONFIG, 'autoPlaySpeed', { min: 0, max: 100 });
const fPhys = pane.addFolder({ title: 'Physics (Nurunu)' });
fPhys.addBinding(CONFIG.physics, 'tension', { min: 10, max: 300 });
fPhys.addBinding(CONFIG.physics, 'friction', { min: 1, max: 100 });
fPhys.addBinding(CONFIG.physics, 'mass', { min: 0.1, max: 5 });

// --- Three.js Setup ---
const canvas = document.querySelector<HTMLCanvasElement>('#canvas')!;
const renderer = new WebGLRenderer({
    canvas: canvas,
    antialias: true,
});
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));

const scene = new Scene();
scene.background = new Color(0x000000); // Pure black for flipbook

const camera = new PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
camera.position.z = 2; // Closer camera for single plane

// --- Single Plane Setup ---
const geometry = new PlaneGeometry(2, 2 * (9 / 16)); // Aspect ratio placeholder
const material = new MeshBasicMaterial({
    transparent: true,
    color: 0xffffff
});
const planeMesh = new Mesh(geometry, material);
scene.add(planeMesh);

// --- Asset Management ---
const loader = new TextureLoader();
const textures: Texture[] = [];
let loadedCount = 0;

const loadImages = (count: number) => {
    // Clear old
    textures.length = 0;
    loadedCount = 0;

    // Determine base path based on source
    // Vite serves /assets/... from src/assets/...
    const basePath = CONFIG.source === 'generated' ? '/assets/generated/' : '/assets/images/';
    console.log(`Loading ${count} images from ${CONFIG.source} (${basePath})...`);

    for (let i = 1; i <= count; i++) {
        // Wrap or just limit? The generated files are guaranteed sequential image_001...
        // Default images are also image_001...
        const fileIdx = i;
        // Note: If we request more than available, backend list API would be better, 
        // but for prototype let's assume existence or loop logic handled by user "imageCount" setting.

        const num = String(fileIdx).padStart(3, '0');
        const path = `${basePath}image_${num}.png`;

        loader.load(path, (tex) => {
            // Store at correct index to maintain order
            textures[i - 1] = tex;
            loadedCount++;
            if (loadedCount === 1) {
                // Set initial texture
                material.map = textures[0];
                material.needsUpdate = true;

                // Adjust aspect ratio based on first image
                const aspect = tex.image.width / tex.image.height;
                planeMesh.scale.x = 1;
                planeMesh.scale.y = 1 / aspect;
            }
        }, undefined, (err) => {
            // console.warn(`Failed to load ${path}`, err);
            // Squelch errors for missing frames if count > actual
        });
    }
};

loadImages(CONFIG.imageCount);

// --- Physics Engine (The "Nurunu" - Frame Based) ---
class Spring {
    target = 0;
    current = 0;
    velocity = 0;
    min = 0;
    max = 0;

    constructor(min: number, max: number) {
        this.min = min;
        this.max = max;
    }

    update(tension: number, friction: number, mass: number, dt: number) {
        const force = this.target - this.current;
        const accel = (force * tension) / mass;
        this.velocity = (this.velocity + accel * dt) * (1 - friction * 0.01);
        this.current += this.velocity * dt;

        // Boundary Logic (Bounce? Clamp?) -> Let's Clamp target, but allow spring to overshoot slightly?
        // Actually for flipbook, infinite scroll or clamp? Let's Clamp.
        // But we clamp the TARGET via interaction, let Physics simply follow.
    }
}

// State
const frameSpring = new Spring(0, CONFIG.imageCount - 1);
let lastPointerY = 0;
let isDragging = false;

// --- Interaction ---
window.addEventListener('pointerdown', (e) => {
    isDragging = true;
    lastPointerY = e.clientY;
});

window.addEventListener('pointermove', (e) => {
    // if (!isDragging) return; // Enable Hover

    // Init lastPointerY if not set (first move)
    if (lastPointerY === 0) lastPointerY = e.clientY;

    const deltaY = lastPointerY - e.clientY; // Drag UP to go forward?
    lastPointerY = e.clientY;

    // Map pixel delta to frame delta
    // e.g. 100px drag = 10 frames
    const frameDelta = (deltaY / window.innerHeight) * CONFIG.imageCount * CONFIG.sensitivity;

    // Add to target
    frameSpring.target += frameDelta;
});

window.addEventListener('pointerup', () => {
    isDragging = false;
    // Optional: Snap to nearest integer frame?
    // frameSpring.target = Math.round(frameSpring.target);
});

// --- Animation Loop ---
const clock = { last: performance.now(), delta: 0 };

const animate = () => {
    requestAnimationFrame(animate);

    const now = performance.now();
    clock.delta = Math.min((now - clock.last) / 1000, 0.1);
    clock.last = now;

    // 1. Auto-Play on Hold
    if (isDragging) {
        // Increment target based on time
        frameSpring.target += CONFIG.autoPlaySpeed * clock.delta;
    }

    // 2. Constrain Target (Clamp)
    // Prevent scrolling beyond image count?
    // Or Loop? "Flip through" often implies looping.
    // Let's Loop for holding!
    // But Spring physics with wrapping is tricky.
    // For now, let's Clamp but maybe reset if it hits end?
    // Or just Clamp.
    frameSpring.target = Math.max(0, Math.min(textures.length - 1, frameSpring.target));

    // 2. Update Physics
    const { tension, friction, mass } = CONFIG.physics;
    frameSpring.update(tension, friction, mass, clock.delta);

    // 3. Apply to Flipbook
    // Get integer frame index
    let frameIndex = Math.round(frameSpring.current);
    // Safe clamp for array access
    frameIndex = Math.max(0, Math.min(textures.length - 1, frameIndex));

    if (textures[frameIndex] && material.map !== textures[frameIndex]) {
        material.map = textures[frameIndex];
        material.needsUpdate = true;
    }

    renderer.render(scene, camera);
};

animate();

// --- Resize ---
window.addEventListener('resize', () => {
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
});

// --- Config Events ---
pane.on('change', (ev) => {
    if (ev.target.label === 'imageCount') {
        loadImages(CONFIG.imageCount);
        frameSpring.target = 0;
        frameSpring.current = 0;
        frameSpring.velocity = 0;
    }
});
