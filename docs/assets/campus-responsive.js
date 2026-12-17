'use strict';
// Pause the illustrations outside the viewport; the global motion switch handles user preference.
(()=>{
 if(!('IntersectionObserver' in window))return;
 const observer=new IntersectionObserver(entries=>entries.forEach(({target,isIntersecting})=>target.classList.toggle('scene-offscreen',!isIntersecting)),{rootMargin:'100px'});
 document.querySelectorAll('[data-page-scene]').forEach(scene=>observer.observe(scene));
})();

// Animate only photos in view. CSS also respects the pause control and reduced motion.
(()=>{
 const photos=document.querySelectorAll('[data-learning-photo]');
 if(!photos.length||!('IntersectionObserver' in window))return;
 const watch=new IntersectionObserver(changes=>{
  for(const {target,isIntersecting} of changes)target.classList.toggle('photo-visible',isIntersecting);
 });
 photos.forEach(photo=>watch.observe(photo));
})();

// Leave contact links and privacy controls clear when the footer reaches the floating controls.
(()=>{
 const footer=document.querySelector('.site-footer');
 if(!footer||!('IntersectionObserver' in window))return;
 const view=new IntersectionObserver(([entry])=>{
  document.body.classList.toggle('footer-in-view',entry.isIntersecting);
 },{rootMargin:'0px 0px -65px'});
 view.observe(footer);
})();
