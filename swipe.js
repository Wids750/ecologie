function initEcoSwipe(cardsData) {
    const container = document.querySelector('.tinder');
    const cardsEl = document.getElementById('cards');
    const allCards = [];
    
    
    cardsData.forEach(data => {
        const card = document.createElement('div');
        card.className = 'tinder--card';
        card.innerHTML = `
            <img src="/static/images/${data.img}" alt="${data.title}">
            <h3>${data.title}</h3>
            <p>${data.text}</p>
        `;
        cardsEl.appendChild(card);
        allCards.push(card);
    });
    
    initCards();
    
    function initCards() {
        const newCards = document.querySelectorAll('.tinder--card:not(.removed)');
        newCards.forEach((card, index) => {
            card.style.zIndex = allCards.length - index;
            card.style.transform = `scale(${(20 - index) / 20}) translateY(-${30 * index}px)`;
            card.style.opacity = (10 - index) / 10;
        });
        container.classList.add('loaded');
    }
    
    
    allCards.forEach(el => {
        const hammertime = new Hammer(el);
        hammertime.on('pan', e => {
            el.classList.add('moving');
        });
        hammertime.on('pan', e => {
            if (!e.deltaX) return;
            container.classList.toggle('tinder_love', e.deltaX > 0);
            container.classList.toggle('tinder_nope', e.deltaX < 0);
            const rotate = e.deltaX * 0.03 * (e.deltaY / 80);
            el.style.transform = `translate(${e.deltaX}px, ${e.deltaY}px) rotate(${rotate}deg)`;
        });
        hammertime.on('panend', e => {
            el.classList.remove('moving');
            container.classList.remove('tinder_love', 'tinder_nope');
            const keep = Math.abs(e.deltaX) < 80 || Math.abs(e.velocityX) < 0.5;
            el.classList.toggle('removed', !keep);
            if (keep) {
                el.style.transform = '';
            } else {
                const moveOutWidth = document.body.clientWidth;
                const endX = Math.max(Math.abs(e.velocityX) * moveOutWidth, moveOutWidth);
                const toX = e.deltaX > 0 ? endX : -endX;
                const endY = Math.abs(e.velocityY) * moveOutWidth;
                const toY = e.deltaY > 0 ? endY : -endY;
                const rotate = e.deltaX * 0.03 * (e.deltaY / 80);
                el.style.transform = `translate(${toX}px, ${toY + e.deltaY}px) rotate(${rotate}deg)`;
                initCards();
            }
        });
    });
    
    
    const nope = document.getElementById('nope');
    const love = document.getElementById('love');
    function createButtonListener(love) {
        return e => {
            const cards = document.querySelectorAll('.tinder--card:not(.removed)');
            if (!cards.length) return;
            const card = cards[0];
            card.classList.add('removed');
            const moveOutWidth = document.body.clientWidth * 1.5;
            card.style.transform = love 
                ? `translate(${moveOutWidth}px, -100px) rotate(-30deg)` 
                : `translate(-${moveOutWidth}px, -100px) rotate(30deg)`;
            initCards();
            e.preventDefault();
        };
    }
    nope.addEventListener('click', createButtonListener(false));
    love.addEventListener('click', createButtonListener(true));
}