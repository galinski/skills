import { test, expect } from '@playwright/test';

test('monthly invoices go out', async ({ page }) => {
  await page.goto('/faktury?miesiac=2026-10');
  await page.getByRole('button', { name: 'Wyślij do KSeF' }).click();
  await expect(page.getByText('Wysłano')).toBeVisible();
});

test('admin export', async ({ page }) => {
  await page.goto('/admin/eksport-klientow');
  const download = page.waitForEvent('download');
  await page.getByRole('button', { name: 'Eksportuj CSV' }).click();
  await (await download).saveAs('downloads/klienci.csv');
});
