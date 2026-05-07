/**
 * Script to transform raw AirNow data files into BigQuery-compatible formats.
 *
 * This script reads the raw .dat files downloaded by 01_extract.mjs and converts
 * them into CSV, JSON-L, and Parquet formats suitable for loading into
 * BigQuery as external tables.
 *
 * Hourly observation data is converted to: CSV, JSON-L, Parquet
 * Site location data is converted to: CSV, JSON-L, GeoParquet (with point geometry)
 *
 * Usage:
 *     node scripts/02_prepare.mjs
 */

import path from 'path';
import { fileURLToPath } from 'url';
import parquet from 'parquetjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const DATA_DIR = path.resolve(__dirname, '..', 'data');

const HOURLY_COLUMNS = [
  'valid_date',
  'valid_time',
  'aqsid',
  'site_name',
  'gmt_offset',
  'parameter_name',
  'reporting_units',
  'value',
  'data_source',
];


// --- Hourly observation data ---

/**
 * Convert raw hourly .dat files for a date to a single CSV file.
 *
 * Reads all 24 HourlyData_*.dat files from data/raw/<date>/,
 * combines them into a single dataset, assigns column names,
 * and writes to data/prepared/hourly/<date>.csv.
 *
 * @param {string} dateStr - Date string in 'YYYY-MM-DD' format.
 */
async function prepareHourlyCsv(dateStr) {
  const dateCompact = dateStr.replace(/-/g, '');
  const allLines = [];

  for (let hour = 0; hour < 24; hour++) {
    const hourStr = String(hour).padStart(2, '0');
    const filename = `HourlyData_${dateCompact}${hourStr}.dat`;
    const filePath = path.join(DATA_DIR, 'raw', dateStr, filename);

    const content = fs.readFileSync(filePath, 'utf-8');
    const lines = content.split('\n').filter(line => line.trim() !== '');
    allLines.push(...lines);
  }

  const rows = allLines.map(line => {
    const values = line.split('|');
    const row = {};
    HOURLY_COLUMNS.forEach((col, i) => {
      row[col] = values[i];
    });
    return row;
  });

  const outputDir = path.join(DATA_DIR, 'prepared', 'hourly');
  fs.mkdirSync(outputDir, { recursive: true });

  const outputPath = path.join(outputDir, `${dateStr}.csv`);
  const header = HOURLY_COLUMNS.join(',');
  const csvRows = rows.map(row =>
    HOURLY_COLUMNS.map(col => row[col]).join(',')
  );
  fs.writeFileSync(outputPath, [header, ...csvRows].join('\n'));
}

/**
 * Convert raw hourly .dat files for a date to newline-delimited JSON.
 *
 * Reads all 24 HourlyData_*.dat files from data/raw/<date>/,
 * combines them, and writes one JSON object per line to
 * data/prepared/hourly/<date>.jsonl.
 *
 * @param {string} dateStr - Date string in 'YYYY-MM-DD' format.
 */
async function prepareHourlyJsonl(dateStr) {
  const dateCompact = dateStr.replace(/-/g, '');
  const allLines = [];

  for (let hour = 0; hour < 24; hour++) {
    const hourStr = String(hour).padStart(2, '0');
    const filename = `HourlyData_${dateCompact}${hourStr}.dat`;
    const filePath = path.join(DATA_DIR, 'raw', dateStr, filename);

    const content = fs.readFileSync(filePath, 'utf-8');
    const lines = content.split('\n').filter(line => line.trim() !== '');
    allLines.push(...lines);
  }

  const rows = allLines.map(line => {
    const values = line.split('|');
    const row = {};
    HOURLY_COLUMNS.forEach((col, i) => {
      row[col] = values[i];
    });
    return row;
  });

  const outputDir = path.join(DATA_DIR, 'prepared', 'hourly');
  fs.mkdirSync(outputDir, { recursive: true });

  const outputPath = path.join(outputDir, `${dateStr}.jsonl`);
  const jsonlRows = rows.map(row => JSON.stringify(row));
  fs.writeFileSync(outputPath, jsonlRows.join('\n'));
}

/**
 * Convert raw hourly .dat files for a date to Parquet format.
 *
 * Reads all 24 HourlyData_*.dat files from data/raw/<date>/,
 * combines them, and writes to data/prepared/hourly/<date>.parquet.
 *
 * @param {string} dateStr - Date string in 'YYYY-MM-DD' format.
 */
async function prepareHourlyParquet(dateStr) {
  async function prepareHourlyParquet(dateStr) {
  const dateCompact = dateStr.replace(/-/g, '');
  const allLines = [];

  for (let hour = 0; hour < 24; hour++) {
    const hourStr = String(hour).padStart(2, '0');
    const filename = `HourlyData_${dateCompact}${hourStr}.dat`;
    const filePath = path.join(DATA_DIR, 'raw', dateStr, filename);
    const content = fs.readFileSync(filePath, 'utf-8');
    const lines = content.split('\n').filter(line => line.trim() !== '');
    allLines.push(...lines);
  }

  const rows = allLines.map(line => {
    const values = line.split('|');
    const row = {};
    HOURLY_COLUMNS.forEach((col, i) => {
      row[col] = values[i];
    });
    return row;
  });

  const outputDir = path.join(DATA_DIR, 'prepared', 'hourly');
  fs.mkdirSync(outputDir, { recursive: true });

  const schema = new parquet.ParquetSchema({
    valid_date:      { type: 'UTF8' },
    valid_time:      { type: 'UTF8' },
    aqsid:           { type: 'UTF8' },
    site_name:       { type: 'UTF8' },
    gmt_offset:      { type: 'UTF8' },
    parameter_name:  { type: 'UTF8' },
    reporting_units: { type: 'UTF8' },
    value:           { type: 'UTF8' },
    data_source:     { type: 'UTF8' },
  });

  const outputPath = path.join(outputDir, `${dateStr}.parquet`);
  const writer = await parquet.ParquetWriter.openFile(schema, outputPath);
  for (const row of rows) {
    await writer.appendRow(row);
  }
  await writer.close();
}
}


// --- Site location data ---

/**
 * Convert monitoring site locations to CSV.
 *
 * Reads the Monitoring_Site_Locations_V2.dat file, deduplicates
 * so there is one row per site (the raw file has one row per
 * site-parameter combination), and writes to
 * data/prepared/sites/site_locations.csv.
 *
 * Uses the most recent date's file from data/raw/.
 */
async function prepareSiteLocationsCsv() {
  throw new Error('Implement this function.');
}

/**
 * Convert monitoring site locations to newline-delimited JSON.
 *
 * Reads the Monitoring_Site_Locations_V2.dat file, deduplicates
 * so there is one row per site (the raw file has one row per
 * site-parameter combination), and writes to
 * data/prepared/sites/site_locations.jsonl.
 *
 * Uses the most recent date's file from data/raw/.
 */
async function prepareSiteLocationsJsonl() {
  throw new Error('Implement this function.');
}

/**
 * Convert monitoring site locations to GeoParquet with point geometry.
 *
 * Reads the Monitoring_Site_Locations_V2.dat file, deduplicates
 * so there is one row per site (the raw file has one row per
 * site-parameter combination), creates point geometries from
 * latitude and longitude, and writes to
 * data/prepared/sites/site_locations.geoparquet.
 *
 * Uses the most recent date's file from data/raw/.
 */
async function prepareSiteLocationsGeoparquet() {
  throw new Error('Implement this function.');
}


// Prepare site locations (only need to do this once)
console.log('Preparing site locations...');
await prepareSiteLocationsCsv();
await prepareSiteLocationsJsonl();
await prepareSiteLocationsGeoparquet();

// Prepare hourly data for each day in July 2024 (backfill)
const startDate = new Date('2024-07-01');
const endDate = new Date('2024-07-31');

let currentDate = startDate;
while (currentDate <= endDate) {
  const dateStr = currentDate.toISOString().split('T')[0];
  console.log(`Preparing hourly data for ${dateStr}...`);
  await prepareHourlyCsv(dateStr);
  await prepareHourlyJsonl(dateStr);
  await prepareHourlyParquet(dateStr);
  currentDate.setDate(currentDate.getDate() + 1);
}

console.log('Done.');
