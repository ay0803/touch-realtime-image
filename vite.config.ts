import { defineConfig } from 'vite';
import { resolve, dirname } from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);

export default defineConfig({
    base: '/touch-realtime-image/', // Essential for GitHub Pages
    root: 'src',
    publicDir: '../public',
    resolve: {
        alias: {
            '/src': resolve(__dirname, './src'),
        },
    },
    server: {
        host: true
    },
    build: {
        outDir: '../dist',
        emptyOutDir: true,
    }
});
