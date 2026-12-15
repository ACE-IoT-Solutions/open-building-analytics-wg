export default {
  testDir: '/tmp/oba-economizer-python-production-20261215/web/browser',
  testMatch: ['economizer-native.spec.ts', 'economizer-w3-performance.spec.ts'],
  workers: 1,
  retries: 0,
  outputDir: '/tmp/oba-econ-final-retained-cohort2-results-20261215',
  use: { baseURL: 'http://127.0.0.1:4255' },
};
