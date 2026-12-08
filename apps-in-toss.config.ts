import { defineConfig } from '@apps-in-toss/web-framework/config';

// appName은 앱인토스 콘솔에 등록한 앱 이름과 같아야 한다
export default defineConfig({
  appName: 'whose-fault',
  permissions: [],
  webBundleDir: 'dist',
});
