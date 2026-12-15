module.exports = {
  testDir: '/tmp/oba-vpacc-learning-test-fix-20261215/web/browser',
  testMatch: ['learning.spec.ts', 'vpacc-native.spec.ts', 'vpacc-native-safety.spec.ts'],
  workers: 1,
  outputDir: process.env.VPACC_REVIEW_OUTPUT,
  use: { baseURL: process.env.VPACC_REVIEW_BASE || 'http://127.0.0.1:4259/' },
};
