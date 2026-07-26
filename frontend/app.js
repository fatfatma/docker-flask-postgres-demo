const form = document.getElementById('ekle-form');
const input = document.getElementById('icerik-input');
const liste = document.getElementById('kayit-listesi');

async function kayitlariGetir() {
  const response = await fetch('/api/liste');
  const kayitlar = await response.json();
  liste.innerHTML = kayitlar
    .map(k => `<li><strong>#${k.id}</strong> ${k.icerik} <em>(${k.zaman})</em></li>`)
    .join('');
}

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  await fetch('/api/ekle', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ icerik: input.value }),
  });
  input.value = '';
  kayitlariGetir();
});

kayitlariGetir();