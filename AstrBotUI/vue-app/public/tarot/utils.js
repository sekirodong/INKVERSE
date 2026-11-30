// 工具函数

// 安全随机数生成
function secureRandom() {
    const array = new Uint32Array(1);
    window.crypto.getRandomValues(array);
    return array[0] / 4294967295;
}

// Fisher-Yates 洗牌算法
function fisherYatesShuffle(array) {
    let m = array.length, t, i;
    while (m) {
        i = Math.floor(secureRandom() * m--);
        t = array[m];
        array[m] = array[i];
        array[i] = t;
    }
    return array;
}

// 从API获取塔罗牌数据
async function generateDeckData() {
    try {
        const response = await fetch('/cards');
        const cards = await response.json();
        
        return cards.map((card, index) => {
            const isMajor = !card.name.includes(' of ');
            let suit = null;
            
            if (!isMajor) {
                if (card.name.includes('Wands')) suit = 'Wands';
                else if (card.name.includes('Cups')) suit = 'Cups';
                else if (card.name.includes('Swords')) suit = 'Swords';
                else if (card.name.includes('Pentacles')) suit = 'Pentacles';
            }
            
            return {
                id: index,
                type: isMajor ? 'Major' : 'Minor',
                name: card.name,
                description: card.description,
                image: card.image,
                number: index,
                suit: suit
            };
        });
    } catch (error) {
        console.error('Failed to load tarot cards:', error);
        return [];
    }
}
