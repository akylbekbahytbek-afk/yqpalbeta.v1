const { test, expect } = require('@playwright/test');

test('public registration route is removed', async ({ page }) => {
  await page.goto('http://localhost:3000/register');
  await expect(page.locator('text=404 - Page Not Found')).toBeVisible();
});
