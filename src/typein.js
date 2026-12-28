/* Minna type-in normalization (pure functions; embedded into Latihan card template).
   Accepts hiragana, katakana, or romaji; normalizes to hiragana without
   punctuation/spaces so one canonical string can be compared. */
function minnaKataToHira(s) {
  return s.replace(/[\u30a1-\u30f6]/g, function (m) {
    return String.fromCharCode(m.charCodeAt(0) - 0x60);
  });
}
var MINNA_ROMAJI_DIGRAPHS = {
  kya: "きゃ", kyu: "きゅ", kyo: "きょ", sha: "しゃ", shu: "しゅ", sho: "しょ",
  sya: "しゃ", syu: "しゅ", syo: "しょ", cha: "ちゃ", chu: "ちゅ", cho: "ちょ",
  tya: "ちゃ", tyu: "ちゅ", tyo: "ちょ", nya: "にゃ", nyu: "にゅ", nyo: "にょ",
  hya: "ひゃ", hyu: "ひゅ", hyo: "ひょ", mya: "みゃ", myu: "みゅ", myo: "みょ",
  rya: "りゃ", ryu: "りゅ", ryo: "りょ", gya: "ぎゃ", gyu: "ぎゅ", gyo: "ぎょ",
  ja: "じゃ", ju: "じゅ", jo: "じょ", jya: "じゃ", jyu: "じゅ", jyo: "じょ",
  bya: "びゃ", byu: "びゅ", byo: "びょ", pya: "ぴゃ", pyu: "ぴゅ", pyo: "ぴょ"
};
var MINNA_ROMAJI_BASIC = {
  a: "あ", i: "い", u: "う", e: "え", o: "お",
  ka: "か", ki: "き", ku: "く", ke: "け", ko: "こ",
  sa: "さ", shi: "し", si: "し", su: "す", se: "せ", so: "そ",
  ta: "た", chi: "ち", ti: "ち", tsu: "つ", tu: "つ", te: "て", to: "と",
  na: "な", ni: "に", nu: "ぬ", ne: "ね", no: "の",
  ha: "は", hi: "ひ", fu: "ふ", hu: "ふ", he: "へ", ho: "ほ",
  ma: "ま", mi: "み", mu: "む", me: "め", mo: "も",
  ya: "や", yu: "ゆ", yo: "よ",
  ra: "ら", ri: "り", ru: "る", re: "れ", ro: "ろ",
  wa: "わ", wo: "を", n: "ん",
  ga: "が", gi: "ぎ", gu: "ぐ", ge: "げ", go: "ご",
  za: "ざ", ji: "じ", zi: "じ", zu: "ず", ze: "ぜ", zo: "ぞ",
  da: "だ", di: "ぢ", du: "づ", de: "で", do: "ど",
  ba: "ば", bi: "び", bu: "ぶ", be: "べ", bo: "ぼ",
  pa: "ぱ", pi: "ぴ", pu: "ぷ", pe: "ぺ", po: "ぽ",
  fa: "ふぁ", fi: "ふぃ", fe: "ふぇ", fo: "ふぉ",
  wi: "うぃ", we: "うぇ", she: "しぇ", che: "ちぇ", je: "じぇ",
  va: "ゔぁ", vi: "ゔぃ", vu: "ゔ", ve: "ゔぇ", vo: "ゔぉ"
};
var MINNA_VOWEL = {};
(function () {
  var rows = [
    ["あかさたなはまやらわがざだばぱぁゃゎ", "あ"],
    ["いきしちにひみりぎじぢびぴぃ", "い"],
    ["うくすつぬふむゆるぐずづぶぷぅゅゔ", "う"],
    ["えけせてねへめれげぜでべぺぇ", "え"],
    ["おこそとのほもよろをごぞどぼぽぉょ", "お"]
  ];
  for (var r = 0; r < rows.length; r++) {
    for (var k = 0; k < rows[r][0].length; k++) {
      MINNA_VOWEL[rows[r][0].charAt(k)] = rows[r][1];
    }
  }
})();

function minnaRomajiToKana(str) {
  str = str.toLowerCase();
  str = str.replace(/ā/g, "aa").replace(/ī/g, "ii").replace(/ū/g, "uu")
           .replace(/ē/g, "ee").replace(/ō/g, "oo");
  var out = "";
  var i = 0;
  var n = str.length;
  while (i < n) {
    var ch = str.charAt(i);
    if (ch === "'" || ch === "’") { i++; continue; }
    if (!/[a-z]/.test(ch)) { out += ch; i++; continue; }
    if (str.substr(i, 3) === "tch") { out += "っ"; i += 1; continue; }
    if (ch !== "n" && i + 1 < n && str.charAt(i + 1) === ch && !/[aiueo]/.test(ch)) {
      out += "っ"; i++; continue;
    }
    if (ch === "n") {
      var nx = str.charAt(i + 1);
      if (nx === "" || !/[aiueoy]/.test(nx)) { out += "ん"; i++; continue; }
      if (nx === "y") {
        var af = str.charAt(i + 2);
        if (af === "" || !/[aiueo]/.test(af)) { out += "ん"; i++; continue; }
      }
    }
    var matched = false;
    for (var len = 3; len >= 1; len--) {
      var sub = str.substr(i, len);
      if (MINNA_ROMAJI_DIGRAPHS[sub]) { out += MINNA_ROMAJI_DIGRAPHS[sub]; i += len; matched = true; break; }
      if (MINNA_ROMAJI_BASIC[sub]) { out += MINNA_ROMAJI_BASIC[sub]; i += len; matched = true; break; }
    }
    if (!matched) { out += ch; i++; }
  }
  return out;
}

function minnaNormalize(str) {
  if (str === null || str === undefined) return "";
  var s = minnaRomajiToKana(String(str));
  s = minnaKataToHira(s);
  var out = "";
  for (var i = 0; i < s.length; i++) {
    var ch = s.charAt(i);
    if (ch === "ー" && out.length) {
      out += (MINNA_VOWEL[out.charAt(out.length - 1)] || "");
    } else {
      out += ch;
    }
  }
  out = out.replace(/[\s\u3000\[\]（）()【】「」『』、。，．,.!?！？・〜～~―\-–—…:：;；"']/g, "");
  return out;
}
