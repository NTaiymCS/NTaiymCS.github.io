const photos = [
    ['8309', 'Museum day', 'Pokemon fossil exhibit'],
    ['8301', 'Making friends', 'Holding a blue and gold macaw'],
    ['profile', 'Chicago', 'By the Chicago River'],
    ['8298', 'Run club', 'A group run beside the park'],
    ['8297', 'Flower power', 'Holding my cat in a sunflower collar'],
    ['8306', 'Live music', 'Me and my mom'],
    ['8300', 'Game night', 'A celebration with friends'],
    ['8302', 'Thrifting day', 'Carrying furniture down the sidewalk'],
    ['8303', 'Old Halloween', 'A old Halloween costume'],
    ['8304', 'Vet Visit', 'Noona on a scale'],
    ['8305', 'Window seat', 'Flea looking out a car window'],
    ['8310', 'A quiet minute', 'Studying at a coffee shot'],
    ['8311', 'From the family album', 'Me as a baby smiling at the camera'],
    ['8312', 'At the gallery', 'Standing in front of a framed poster'],
    ['8313', 'A good time', 'Friends being silly']
];
let current = 0;
const get = id => document.getElementById(id);
const modal = document.querySelector('dialog');

function show(index) {
    current = (index + photos.length) % photos.length;
    const [name, title, alt] = photos[current];
    const ext = ['8303', '8310', '8312', '8313'].includes(name) ? 'PNG' : 'jpg';
    get('photo').src = name === 'profile' ? 'assets/profile.jpg' : 'pics/IMG_' + name + '.' + ext;
    get('photo').alt = alt;
    get('caption').textContent = title;
    get('count').textContent = (current + 1) + ' / ' + photos.length;
    if (modal.open) enlarge();
}

function enlarge() {
    get('large').src = get('photo').src;
    get('large').alt = get('photo').alt;
    if (!modal.open) modal.showModal();
}
get('prev').onclick = () => show(current - 1);
get('next').onclick = () => show(current + 1);
get('enlarge').onclick = enlarge;
get('close').onclick = () => modal.close();
document.addEventListener('keydown', event => {
    if (!modal.open && !event.target.closest('.gallery')) return;
    if (event.key === 'ArrowLeft') show(current - 1);
    if (event.key === 'ArrowRight') show(current + 1);
});
for (const image of [get('photo'), get('large')]) {
    let start;
    image.addEventListener('touchstart', e => {
        start = e.touches[0];
    }, {
        passive: true
    });
    image.addEventListener('touchend', e => {
        if (!start) return;
        const end = e.changedTouches[0],
            dx = end.clientX - start.clientX;
        if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(end.clientY - start.clientY)) show(current + (dx < 0 ? 1 : -1));
        start = null;
    }, {
        passive: true
    });
}