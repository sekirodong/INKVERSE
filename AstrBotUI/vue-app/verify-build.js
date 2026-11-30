/**
 * 构建验证脚本
 * 验证生产构建的完整性和质量
 */

import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const distDir = path.join(__dirname, 'dist');

// 颜色输出
const colors = {
  reset: '\x1b[0m',
  green: '\x1b[32m',
  red: '\x1b[31m',
  yellow: '\x1b[33m',
  blue: '\x1b[34m',
};

function log(message, color = 'reset') {
  console.log(`${colors[color]}${message}${colors.reset}`);
}

function checkFileExists(filePath, description) {
  const fullPath = path.join(distDir, filePath);
  if (fs.existsSync(fullPath)) {
    const stats = fs.statSync(fullPath);
    const sizeKB = (stats.size / 1024).toFixed(2);
    log(`✓ ${description}: ${sizeKB} KB`, 'green');
    return true;
  } else {
    log(`✗ ${description}: 文件不存在`, 'red');
    return false;
  }
}

function checkDirectory(dirPath, description) {
  const fullPath = path.join(distDir, dirPath);
  if (fs.existsSync(fullPath) && fs.statSync(fullPath).isDirectory()) {
    const files = fs.readdirSync(fullPath);
    log(`✓ ${description}: ${files.length} 个文件`, 'green');
    return true;
  } else {
    log(`✗ ${description}: 目录不存在`, 'red');
    return false;
  }
}

function getDirectorySize(dirPath) {
  let totalSize = 0;
  
  function calculateSize(currentPath) {
    const files = fs.readdirSync(currentPath);
    
    files.forEach(file => {
      const filePath = path.join(currentPath, file);
      const stats = fs.statSync(filePath);
      
      if (stats.isDirectory()) {
        calculateSize(filePath);
      } else {
        totalSize += stats.size;
      }
    });
  }
  
  calculateSize(dirPath);
  return totalSize;
}

function checkBuildQuality() {
  log('\n=== 构建质量检查 ===\n', 'blue');
  
  // 检查总体大小
  const totalSize = getDirectorySize(distDir);
  const totalSizeMB = (totalSize / 1024 / 1024).toFixed(2);
  log(`总构建大小: ${totalSizeMB} MB`, 'blue');
  
  if (totalSize > 5 * 1024 * 1024) {
    log('⚠ 警告: 构建体积较大，建议优化', 'yellow');
  }
  
  // 检查 JS 文件
  const jsDir = path.join(distDir, 'js');
  if (fs.existsSync(jsDir)) {
    const jsFiles = fs.readdirSync(jsDir);
    let largeFiles = 0;
    
    jsFiles.forEach(file => {
      const filePath = path.join(jsDir, file);
      const stats = fs.statSync(filePath);
      const sizeKB = stats.size / 1024;
      
      if (sizeKB > 500) {
        log(`⚠ 大文件: ${file} (${sizeKB.toFixed(2)} KB)`, 'yellow');
        largeFiles++;
      }
    });
    
    if (largeFiles === 0) {
      log('✓ 所有 JS 文件大小合理', 'green');
    }
  }
  
  // 检查代码分割
  const jsFiles = fs.readdirSync(path.join(distDir, 'js'));
  const vendorFiles = jsFiles.filter(f => f.includes('vendor'));
  
  if (vendorFiles.length > 0) {
    log(`✓ 代码分割成功: ${vendorFiles.length} 个 vendor 文件`, 'green');
  } else {
    log('⚠ 警告: 未检测到 vendor 分割', 'yellow');
  }
}

function verifyBuild() {
  log('\n=== 开始验证构建 ===\n', 'blue');
  
  // 检查 dist 目录是否存在
  if (!fs.existsSync(distDir)) {
    log('✗ dist 目录不存在，请先运行 npm run build', 'red');
    process.exit(1);
  }
  
  let allChecks = true;
  
  // 检查必需文件
  log('检查必需文件:', 'blue');
  allChecks &= checkFileExists('index.html', 'index.html');
  
  // 检查目录
  log('\n检查目录结构:', 'blue');
  allChecks &= checkDirectory('js', 'JavaScript 目录');
  allChecks &= checkDirectory('css', 'CSS 目录');
  
  // 检查关键文件
  log('\n检查关键文件:', 'blue');
  const jsDir = path.join(distDir, 'js');
  const cssDir = path.join(distDir, 'css');
  
  if (fs.existsSync(jsDir)) {
    const jsFiles = fs.readdirSync(jsDir);
    const hasVueVendor = jsFiles.some(f => f.includes('vue-vendor'));
    const hasMainJs = jsFiles.some(f => f.includes('index'));
    
    if (hasVueVendor) {
      log('✓ Vue vendor 文件存在', 'green');
    } else {
      log('⚠ Vue vendor 文件不存在', 'yellow');
    }
    
    if (hasMainJs) {
      log('✓ 主入口文件存在', 'green');
    } else {
      log('✗ 主入口文件不存在', 'red');
      allChecks = false;
    }
  }
  
  if (fs.existsSync(cssDir)) {
    const cssFiles = fs.readdirSync(cssDir);
    const hasMainCss = cssFiles.some(f => f.includes('index'));
    
    if (hasMainCss) {
      log('✓ 主样式文件存在', 'green');
    } else {
      log('⚠ 主样式文件不存在', 'yellow');
    }
  }
  
  // 检查 index.html 内容
  log('\n检查 index.html:', 'blue');
  const indexPath = path.join(distDir, 'index.html');
  const indexContent = fs.readFileSync(indexPath, 'utf-8');
  
  if (indexContent.includes('<script')) {
    log('✓ index.html 包含 script 标签', 'green');
  } else {
    log('✗ index.html 缺少 script 标签', 'red');
    allChecks = false;
  }
  
  if (indexContent.includes('<link') && indexContent.includes('stylesheet')) {
    log('✓ index.html 包含样式链接', 'green');
  } else {
    log('⚠ index.html 可能缺少样式链接', 'yellow');
  }
  
  // 检查构建质量
  checkBuildQuality();
  
  // 最终结果
  log('\n=== 验证结果 ===\n', 'blue');
  if (allChecks) {
    log('✓ 构建验证通过！可以部署到生产环境。', 'green');
    log('\n下一步:', 'blue');
    log('1. 运行 npm run preview 预览生产版本', 'blue');
    log('2. 将 dist 目录部署到服务器', 'blue');
    log('3. 配置 Nginx 或其他 Web 服务器', 'blue');
    process.exit(0);
  } else {
    log('✗ 构建验证失败，请检查上述错误。', 'red');
    process.exit(1);
  }
}

// 运行验证
verifyBuild();
