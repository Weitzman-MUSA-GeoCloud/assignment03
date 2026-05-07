/**
 * Script to extract AirNow data files for a range of dates.
 *
 * This script downloads hourly air quality observation data and monitoring
 * site location data from the EPA's AirNow program. Files are saved into
 * a date-organized folder structure under data/raw/.
 *
 * AirNow files are hosted at:
 *     https://files.airnowtech.org/?prefix=airnow/
 *
 * Usage:
 *     node scripts/01_extract.mjs
 */

import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const DATA_DIR = path.resolve(__dirname, '..', 'data');

/**
 * Download AirNow data files for a single date.
 *
 * Downloads all 24 HourlyData files (hours 00-23) and the
 * Monitoring_Site_Locations_V2.dat file for the specified date,
 * saving them into data/raw/YYYY-MM-DD/.
 *
 * @param {string} dateStr - Date string in 'YYYY-MM-DD' format.
 *                           For example, '2024-07-01'.
 */
async function downloadDataForDate(dateStr) {
  const dateCompact = dateStr.replace(/-/g, '');
  const outputDir = path.join(DATA_DIR, 'raw', dateStr);
  fs.mkdirSync(outputDir, { recursive: true });

  for (let hour = 0; hour < 24; hour++) {
    const hourStr = String(hour).padStart(2, '0');
    const filename = `HourlyData_${dateCompact}${hourStr}.dat`;
    const url = `https://s3-us-west-1.amazonaws.com/files.airnowtech.org/airnow/${dateStr.slice(0,4)}/${dateCompact}/${filename}`;
    const outputPath = path.join(outputDir, filename);
    const response = await fetch(url);
    const buffer = await response.arrayBuffer();
    fs.writeFileSync(outputPath, Buffer.from(buffer));
    console.log(`  Downloaded: ${filename}`);
  }

  const siteFile = 'Monitoring_Site_Locations_V2.dat';
  const siteUrl = `https://s3-us-west-1.amazonaws.com/files.airnowtech.org/airnow/${dateStr.slice(0,4)}/${dateCompact}/${siteFile}`;
  const siteOutputPath = path.join(outputDir, siteFile);
  const siteResponse = await fetch(siteUrl);
  const siteBuffer = await siteResponse.arrayBuffer();
  fs.writeFileSync(siteOutputPath, Buffer.from(siteBuffer));
  console.log(`  Downloaded: ${siteFile}`);
}

// Download data for July 2024
const startDate = new Date('2024-07-01');
const endDate = new Date('2024-07-31');

let currentDate = startDate;
while (currentDate <= endDate) {
  const dateStr = currentDate.toISOString().split('T')[0];
  console.log(`Downloading data for ${dateStr}...`);
  await downloadDataForDate(dateStr);
  currentDate.setDate(currentDate.getDate() + 1);
}

console.log('Done.');
