import {defineConfig} from '@playwright/test';
export default defineConfig({testDir:'.',testMatch:'chw-async.spec.ts',workers:1,retries:0,maxFailures:1,timeout:60000,expect:{timeout:15000},outputDir:'browser-async-first',reporter:[['list'],['json',{outputFile:'browser-async-first.json'}]],use:{baseURL:'http://127.0.0.1:4364',trace:'retain-on-failure',screenshot:'only-on-failure',headless:true}});
