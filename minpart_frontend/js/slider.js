// Слайдер на главной странице
document.addEventListener('DOMContentLoaded', () => {
    const slider = document.querySelector('.js-main-intro-slider');
    if (!slider) return;

    const slides = slider.querySelectorAll('.main-intro__slide');
    
    if (slides.length === 0) return;

    let currentSlide = 0;
    let slideInterval;

    function goToSlide(index) {
        if (index < 0 || index >= slides.length) return;
        if (index === currentSlide) return;
        
        // Плавное удаление активного класса
        slides[currentSlide].classList.remove('active');
        
        currentSlide = index;
        
        // Добавляем активный класс для плавного перехода
        slides[currentSlide].classList.add('active');
    }

    function nextSlide() {
        const next = (currentSlide + 1) % slides.length;
        goToSlide(next);
    }

    function prevSlide() {
        const prev = (currentSlide - 1 + slides.length) % slides.length;
        goToSlide(prev);
    }

    function startSlider() {
        stopSlider();
        slideInterval = setInterval(nextSlide, 4000);
    }

    function stopSlider() {
        if (slideInterval) {
            clearInterval(slideInterval);
            slideInterval = null;
        }
    }

    // Запуск слайдера
    startSlider();
});
