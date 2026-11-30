import { test as setup } from '@playwright/test';

setup('log in', async ({ page }) => {
  await page.goto('/logowanie');
  await page.getByLabel('E-mail').fill('ksiegowa@biuro-rachunkowe.example');
  await page.getByLabel('Hasło').fill(process.env.PROD_PASSWORD!);
  await page.getByRole('button', { name: 'Zaloguj' }).click();
  await page.context().storageState({ path: 'tests/auth.json' });
});
