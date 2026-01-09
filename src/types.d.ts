declare module 'three/webgpu' {
    export * from 'three';
    // Add specific exports if needed or just alias standard THREE
    export class WebGPURenderer extends THREE.WebGLRenderer {
        constructor(parameters?: any);
    }
}
