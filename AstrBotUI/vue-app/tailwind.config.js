/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{vue,js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        // Song-Dynasty Editorial Scroll Palette (方向 A)
        paper: '#F6F3EC',
        'paper-card': '#FCFBF8',
        'paper-muted': '#EFEAE0',
        ink: '#1F2326',
        'ink-muted': '#4A5056',
        'ink-soft': '#757C82',
        rouge: '#B8433E',       // 印泥朱砂 (upgraded from pastel pink for WCAG AA)
        bamboo: '#4F7267',      // 龙泉青瓷
        gamboge: '#B5853B',     // 古藤黄
        celadon: '#4F7267',
        cinnabar: '#B8433E',
        ochre: '#B5853B',
        indigo: '#395266',
      },
      fontFamily: {
        ink: ['"Noto Serif SC"', '"Songti SC"', '"STSong"', 'Georgia', 'serif'],
        sans: ['"PingFang SC"', '"Hiragino Sans GB"', '"Noto Sans SC"', '"Microsoft YaHei"', 'system-ui', 'sans-serif'],
      },
      borderRadius: {
        '3xl': '18px',
        '4xl': '22px',
        '5xl': '28px',
      },
      screens: {
        'xs': '375px',
        'sm': '640px',
        'md': '768px',
        'lg': '1024px',
        'xl': '1280px',
        '2xl': '1536px',
      },
    },
  },
  plugins: [],
}
