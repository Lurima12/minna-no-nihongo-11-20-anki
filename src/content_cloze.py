"""Cloze (Latihan Bunpou) definitions for Pelajaran 11–20: one per grammar section
that has at least one numbered example (44 of 52; CR-1 exceptions: L11 §1,
L14 §1, L14 §2, L17 §1, L18 §1, L19 §1, L20 §1, L20 §2 carry no example sentence).

sec   = grammar section number (as printed in the md)
ex    = 0-based index of the numbered example inside that section
blank = exact substring (as written in md, furigana included) to hide
exp   = Indonesian explanation shown on the back
"""

CLOZE = {
11: [
 dict(sec=2, ex=0, blank="4(よっ)つ", exp="Kata bantu bilangan ～つ dipakai untuk menghitung benda secara umum: 4(よっ)つ = empat buah (dibaca よっつ)."),
 dict(sec=3, ex=0, blank="に", exp="Pola Kata Keterangan Bilangan (jangka waktu) に ～回 Kata Kerja: partikel に menandai periode/frekuensi (1か月に 2回 = dua kali sebulan)."),
 dict(sec=4, ex=0, blank="だけ", exp="だけ berarti 'hanya' dan diletakkan setelah kata benda/kata keterangan bilangan: 1人だけ = hanya satu orang."),
],
12: [
 dict(sec=1, ex=1, blank="じゃ ありませんでした", exp="Bentuk lampau negatif kalimat nominal/adjektiva な: ～でした → ～じゃ ありませんでした (tidak ... kemarin)."),
 dict(sec=2, ex=1, blank="なかった", exp="Bentuk lampau negatif kata sifat い: buang い lalu ～くなかったです (楽しくない → 楽しくなかったです)."),
 dict(sec=3, ex=0, blank="より", exp="Pola Kata Benda₁ は Kata Benda₂ より Kata Sifat です: より menandai pembanding ('lebih ... daripada')."),
 dict(sec=4, ex=0, blank="どちら", exp="Pola ～と ～と どちらが Kata Sifat ですか menanyakan mana yang lebih ... di antara dua pilihan; jawabannya ～の ほうが."),
 dict(sec=5, ex=0, blank="いちばん", exp="いちばん + Kata Sifat menyatakan tingkat paling (superlatif) dalam kelompok: [の 中] で 何が いちばん おいしいですか."),
 dict(sec=6, ex=0, blank="の", exp="Kata Sifat の: の menggantikan kata benda yang sudah disebut (カリナさんの かばん → カリナさんのです)."),
],
13: [
 dict(sec=1, ex=0, blank="が", exp="Kata Benda が 欲しいです: objek yang diinginkan ditandai partikel が (bukan を)."),
 dict(sec=2, ex=0, blank="たい", exp="Kata Kerja Bentuk ます (tanpa ます) + たいです = ingin melakukan sesuatu (行きます → 行きたいです)."),
 dict(sec=3, ex=0, blank="に", exp="Kata Kerja Bentuk ます (tanpa ます) + に 行きます/来ます/帰ります: に menyatakan tujuan aktivitas (食べに 行きます = pergi untuk makan)."),
 dict(sec=4, ex=0, blank="どこか", exp="どこか = 'suatu tempat' (tempat yang tidak ditentukan); partikel へ boleh diikuti: どこか[へ] 行きましたか."),
 dict(sec=5, ex=0, blank="ご", exp="Prefiks ご～ pada kata benda (mis. ご注文, ご家族) menunjukkan kesopanan/rasa hormat."),
],
14: [
 dict(sec=3, ex=0, blank="て ください", exp="Kata Kerja Bentuk て + ください = 'tolong lakukan ...' (permintaan sopan)."),
 dict(sec=4, ex=0, blank="て います", exp="Kata Kerja Bentuk て + います menyatakan aksi yang sedang berlangsung (sedang menelepon)."),
 dict(sec=5, ex=0, blank="ましょうか", exp="Kata Kerja Bentuk ます + ましょうか = 'boleh saya/bagaimana kalau saya ...?' (menawarkan bantuan atau mengajak)."),
 dict(sec=6, ex=0, blank="が", exp="Partikel が menandai subjek/objek yang menjadi pokok perhatian: 雨が 降って います (sedang hujan)."),
 dict(sec=7, ex=0, blank="が", exp="すみませんが、… = 'maaf/permisi, ...' — dipakai untuk membuka permintaan atau pertanyaan dengan sopan."),
],
15: [
 dict(sec=1, ex=0, blank="ても いいですか", exp="Kata Kerja Bentuk て + も いいですか = 'bolehkah saya ...?' (meminta izin)."),
 dict(sec=2, ex=0, blank="ては いけません", exp="Kata Kerja Bentuk て + は いけません = 'tidak boleh melakukan ...' (larangan)."),
 dict(sec=3, ex=0, blank="て います", exp="Bentuk て います di sini menyatakan keadaan hasil aksi yang masih berlangsung: 結婚して います = sudah menikah."),
 dict(sec=4, ex=0, blank="に", exp="Partikel に menandai tempat tujuan/keberadaan untuk kata kerja seperti 入ります, 座ります, 乗ります: ここに 入っては いけません."),
 dict(sec=5, ex=0, blank="に", exp="Pola Tempat に Kata Benda を Kata Kerja: に menandai tempat meletakkan/menulis sesuatu (ここに 車を 止めて ください)."),
],
16: [
 dict(sec=1, ex=2, blank="くて", exp="Kata sifat い bentuk ～くて menyambung dua sifat/kalimat: 若くて、元気です (muda dan sehat)."),
 dict(sec=2, ex=0, blank="てから", exp="Kata Kerja Bentuk て + から = 'setelah melakukan ...' (menunjukkan urutan aksi)."),
 dict(sec=3, ex=0, blank="が", exp="Pola Kata Benda₁ は Kata Benda₂ が Kata Sifat です: が menandai bagian/sifat yang dibicarakan (大阪は 食べ物が おいしいです)."),
 dict(sec=4, ex=0, blank="を", exp="Partikel を menandai titik awal/tempat yang ditinggalkan: うちを 出ます (keluar dari rumah), 電車を 降ります (turun dari kereta)."),
 dict(sec=5, ex=0, blank="どうやって", exp="どうやって = 'dengan cara bagaimana' (menanyakan cara/metode)."),
 dict(sec=6, ex=0, blank="どれ", exp="どれ dipakai untuk menanyakan 'yang mana' dari tiga pilihan atau lebih (tanpa kata benda setelahnya)."),
],
17: [
 dict(sec=2, ex=0, blank="ないで ください", exp="Kata Kerja Bentuk ない + で ください = 'jangan lakukan ...' (permintaan larangan)."),
 dict(sec=3, ex=0, blank="なければ なりません", exp="Kata Kerja Bentuk ない (～ない → ～なければ) + なりません = 'harus melakukan ...'."),
 dict(sec=4, ex=0, blank="なくても いいです", exp="Kata Kerja Bentuk ない → ～なくても いいです = 'tidak perlu melakukan ...'."),
 dict(sec=5, ex=0, blank="は", exp="Partikel は menopikkan objek ke depan kalimat sehingga menjadi topik: 荷物は ここに 置かないで ください."),
 dict(sec=6, ex=0, blank="までに", exp="～までに menandai batas waktu ('paling lambat ...'): 5時までに 終わります = selesai paling lambat pukul 5."),
],
18: [
 dict(sec=2, ex=2, blank="ことが できます", exp="Kata Kerja Bentuk Kamus + ことが できます = 'dapat melakukan ...' (menyatakan kemampuan)."),
 dict(sec=3, ex=1, blank="ことです", exp="Kata Kerja Bentuk Kamus + こと (= hal/nomina) dipakai setelah 趣味は untuk menyebut kegiatan sebagai hobi."),
 dict(sec=4, ex=0, blank="まえに", exp="Kata Kerja Bentuk Kamus + まえに = 'sebelum melakukan ...' (Kata Benda の まえに juga dipakai)."),
 dict(sec=5, ex=0, blank="なかなか", exp="なかなか + bentuk negatif = 'tidak mudah'/'jarang' (なかなか 見る ことが できません)."),
 dict(sec=6, ex=0, blank="ぜひ", exp="ぜひ = 'sungguh-sungguh'/'pasti' — menekankan keinginan atau ajakan (ぜひ 行きたいです)."),
],
19: [
 dict(sec=2, ex=0, blank="た ことが あります", exp="Kata Kerja Bentuk た + ことが あります = 'pernah melakukan ...' (pengalaman)."),
 dict(sec=3, ex=0, blank="たり", exp="Kata Kerja Bentuk たり、Kata Kerja Bentuk たり します = melakukan beberapa hal (antara lain ... dan ...)."),
 dict(sec=4, ex=0, blank="く なります", exp="Kata sifat い: buang い + く なります = 'menjadi ...' (寒い → 寒く なります)."),
],
20: [
 dict(sec=3, ex=0, blank="む", exp="Percakapan Bentuk Biasa: 飲む adalah bentuk kamus/biasa dari 飲みます; dipakai kepada teman akrab."),
],
}
