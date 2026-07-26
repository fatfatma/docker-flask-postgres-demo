import os
from html import escape

import psycopg2
from flask import Flask, jsonify, request

app = Flask(__name__)

TABLO_ADI = 'kayitlar'


def veritabanina_baglan():
  conn = psycopg2.connect(
      host=os.environ.get('DB_HOST', 'db'),
      database=os.environ.get('DB_NAME', 'testdb'),
      user=os.environ.get('DB_USER', 'postgres'),
      password=os.environ.get('DB_PASSWORD', 'secret'),
  )
  return conn


def tabloyu_hazirla():
  conn = veritabanina_baglan()
  try:
    with conn.cursor() as cursor:
      cursor.execute(
          f'''
          CREATE TABLE IF NOT EXISTS {TABLO_ADI} (
            id SERIAL PRIMARY KEY,
            icerik TEXT NOT NULL,
            olusturulma_zamani TIMESTAMPTZ NOT NULL DEFAULT NOW()
          )
          '''
      )
    conn.commit()
  finally:
    conn.close()


def yeni_kayit_ekle(icerik):
  conn = veritabanina_baglan()
  try:
    with conn.cursor() as cursor:
      cursor.execute(
          f'INSERT INTO {TABLO_ADI} (icerik) VALUES (%s) RETURNING id, olusturulma_zamani',
          (icerik,),
      )
      kayit_id, olusturulma_zamani = cursor.fetchone()
    conn.commit()
    return kayit_id, olusturulma_zamani
  finally:
    conn.close()


def kayitlari_listele():
  conn = veritabanina_baglan()
  try:
    with conn.cursor() as cursor:
      cursor.execute(
          f'SELECT id, icerik, olusturulma_zamani FROM {TABLO_ADI} ORDER BY id DESC'
      )
      return cursor.fetchall()
  finally:
    conn.close()


@app.route('/')
def ana_sayfa():
  return '''
  <h1>Flask + PostgreSQL Mini Uygulama</h1>
  <p><a href="/ekle">/ekle</a> ile bir kayıt ekle, <a href="/liste">/liste</a> ile kayıtları gör.</p>
  '''


@app.route('/ekle')
def ekle():
  icerik = request.args.get('icerik', 'Merhaba, Docker!')
  try:
    kayit_id, olusturulma_zamani = yeni_kayit_ekle(icerik)
    return (
        f'<h1>Kayıt eklendi</h1>'
        f'<p>ID: {kayit_id}</p>'
        f'<p>İçerik: {escape(icerik)}</p>'
        f'<p>Zaman: {olusturulma_zamani}</p>'
        f'<p><a href="/liste">Kayıtları listele</a></p>'
    )
  except Exception as e:
    return f'Kayıt eklenemedi: {escape(str(e))}', 500


@app.route('/liste')
def liste():
  try:
    kayitlar = kayitlari_listele()
    satirlar = ''.join(
        f'<li><strong>#{kayit_id}</strong> {escape(icerik)} <em>({olusturulma_zamani})</em></li>'
        for kayit_id, icerik, olusturulma_zamani in kayitlar
    )
    if not satirlar:
      satirlar = '<li>Henüz kayıt yok.</li>'
    return f'<h1>Kayıtlar</h1><ul>{satirlar}</ul><p><a href="/ekle">Yeni kayıt ekle</a></p>'
  except Exception as e:
    return f'Kayıtlar listelenemedi: {escape(str(e))}', 500


@app.route('/api/liste')
def api_liste():
  kayitlar = kayitlari_listele()
  return jsonify([
      {
          'id': kayit[0],
          'icerik': kayit[1],
          'zaman': kayit[2].isoformat(),
      }
      for kayit in kayitlar
  ])


@app.route('/api/ekle', methods=['POST'])
def api_ekle():
  data = request.get_json(force=True)
  icerik = (data.get('icerik') or '').strip()
  if not icerik:
    return jsonify({'hata': 'icerik bos olamaz'}), 400
  kayit_id, olusturulma_zamani = yeni_kayit_ekle(icerik)
  return jsonify({
      'id': kayit_id,
      'icerik': icerik,
      'zaman': olusturulma_zamani.isoformat(),
  }), 201


tabloyu_hazirla()


if __name__ == '__main__':
  # 0.0.0.0 olması ÇOK önemli (Docker dışından erişim için)
  app.run(host='0.0.0.0', port=5000)