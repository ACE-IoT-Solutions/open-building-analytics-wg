import {defineConfig} from '@playwright/test';
export default defineConfig({testDir:'.',testMatch:'chw-negatives.spec.ts',workers:1,retries:0,maxFailures:1,timeout:60000,expect:{timeout:15000},outputDir:'browser-negatives-first',reporter:[['list'],['json',{outputFile:'browser-negatives-first.json'}]],use:{trace:'retain-on-failure',screenshot:'only-on-failure',headless:true}});
