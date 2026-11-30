// 快速测试脚本 - 验证AETHERIA整合
const fs = require('fs');
const path = require('path');

console.log('========================================');
console.log('AETHERIA 整合验证测试');
console.log('========================================\n');

// 检查必需文件
const requiredFiles = [
    'index-aetheria.html',
    'styles-aetheria.css',
    'script-aetheria.js',
    'app.js',
    '.env',
    'AETHERIA_GUIDE.md',
    'START_AETHERIA.bat'
];

let allFilesExist = true;

console.log('1. 检查必需文件...');
requiredFiles.forEach(file => {
    const exists = fs.existsSync(path.join(__dirname, file));
    const status = exists ? '✅' : '❌';
    console.log(`   ${status} ${file}`);
    if (!exists) allFilesExist = false;
});

console.log('\n2. 检查.env配置...');
const envContent = fs.readFileSync(path.join(__dirname, '.env'), 'utf8');
const hasDeepSeekKey = envContent.includes('DEEPSEEK_API_KEY');
console.log(`   ${hasDeepSeekKey ? '✅' : '❌'} DEEPSEEK_API_KEY 已配置`);

console.log('\n3. 检查app.js配置...');
const appContent = fs.readFileSync(path.join(__dirname, 'app.js'), 'utf8');
const hasDeepSeekRoute = appContent.includes('/api/deepseek');
const hasAetheriaRoute = appContent.includes('/aetheria');
console.log(`   ${hasDeepSeekRoute ? '✅' : '❌'} DeepSeek API 路由`);
console.log(`   ${hasAetheriaRoute ? '✅' : '❌'} AETHERIA 路由`);

console.log('\n4. 检查依赖包...');
const hasNodeModules = fs.existsSync(path.join(__dirname, 'node_modules'));
console.log(`   ${hasNodeModules ? '✅' : '❌'} node_modules 已安装`);

console.log('\n========================================');
if (allFilesExist && hasDeepSeekKey && hasDeepSeekRoute && hasAetheriaRoute && hasNodeModules) {
    console.log('✅ 整合验证通过！');
    console.log('\n可以启动项目了：');
    console.log('   npm start');
    console.log('\n然后访问：');
    console.log('   http://localhost:3000/aetheria');
} else {
    console.log('❌ 整合验证失败，请检查上述问题');
}
console.log('========================================\n');
