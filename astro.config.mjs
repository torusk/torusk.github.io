import { defineConfig } from 'astro/config';

export default defineConfig({
  site: 'https://torusk.github.io',
  output: 'static',
  build: {
    format: 'directory',
  },
  markdown: {
    shikiConfig: {
      theme: 'github-dark',
    },
  },
});
