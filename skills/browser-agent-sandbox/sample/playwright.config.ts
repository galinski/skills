import { defineConfig } from '@playwright/test';

export default defineConfig({
  testDir: './tests',
  use: {
    baseURL: 'https://app.biuro-rachunkowe.example',
    storageState: 'tests/auth.json',
    acceptDownloads: true,
    launchOptions: {
      downloadsPath: './downloads',
      args: ['--allow-file-access-from-files'],
    },
  },
  projects: [
    { name: 'setup', testMatch: /login\.setup\.ts/ },
    { name: 'e2e', dependencies: ['setup'] },
  ],
});
