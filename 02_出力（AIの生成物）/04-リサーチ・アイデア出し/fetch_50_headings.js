const fs = require('fs');
const https = require('https');

const articles = [
  {"title": "夫婦を「同居人」に変える「産後ガルガル期」", "url": "https://note.com/matsuhiro/n/nce9eeb305bea"},
  {"title": "日本型セックスレスの正体", "url": "https://note.com/djaoi_note/n/n64ba77fc5b77"},
  {"title": "妻を「可愛い」と褒めるな！？60%の夫が陥るまさかの罠", "url": "https://note.com/mywife_strategy/n/n51164cf3b698"},
  {"title": "夫の拒否によるセックスレス", "url": "https://note.com/hip_flea7043/n/nf5225a68a34c"},
  {"title": "セックスレスで離婚を告げられる", "url": "https://note.com/hip_flea7043/n/n3323aa57b2df"},
  {"title": "私はついにセックスを諦める。", "url": "https://note.com/hip_flea7043/n/n9836a2d55e9f"},
  {"title": "妻は困っていない。でも僕は限界だった｜セックスレスが男性の自己肯定感を壊すまで", "url": "https://note.com/fair_vole4792/n/n9828a9ef07d1"},
  {"title": "セックスレス。夫婦とは何かわからなくなる。", "url": "https://note.com/hip_flea7043/n/nd2cb62135942"},
  {"title": "【50代夫婦 磨き直しノート④】なぜ触れなくなるのか｜50代夫婦の“心の断絶”を修復する方法", "url": "https://note.com/juicy_pika7924/n/n1444b34016dc"},
  {"title": "信頼がない。また浮気している？", "url": "https://note.com/hip_flea7043/n/nd56c633ab13f"},
  {"title": "はじめてのnote｜セックスレスが辛すぎて悟りをひらきたい", "url": "https://note.com/dear_macaw7528/n/ncdeebfdc9136"},
  {"title": "「職場でも家庭でも満たされない」30〜40代がもう一つの居場所を作った話｜副業と既婚者恋愛のリアル", "url": "https://note.com/fair_vole4792/n/nd5698202a89d"},
  {"title": "ひと夏の恋は続く 　私のために、あの唄を歌って", "url": "https://note.com/yamaneko6621/n/n0faf203d3b07"},
  {"title": "22ヶ月の治療で得た「考え方の変化」続", "url": "https://note.com/dekinaiotoko___/n/nb479237d0608"},
  {"title": "素顔のわたし", "url": "https://note.com/brisk_clam1443/n/n0788a4f10c3f"},
  {"title": "夫婦でも好きでいるためには工夫が必要と思う", "url": "https://note.com/fair_toucan4569/n/n614c501b141f"},
  {"title": "風俗嬢として過ごした日々の記録⑦「“セックスレス”は問題の表層でしかない理由」", "url": "https://note.com/royal_magpie9864/n/n30d1909543e1"},
  {"title": "初めて浮気に気づいた日", "url": "https://note.com/hip_flea7043/n/nf6c0582bcffe"},
  {"title": "【はじめてのnote】不倫三昧の取り返しはつかない。それでも僕は「なぜ家族を裏切れたのか」の答えを探さなくてはならない", "url": "https://note.com/yamaneko6621/n/n42059374187f"},
  {"title": "セックスレスだけど仲はいい夫婦は、おかしいですか？", "url": "https://note.com/modern_seal8954/n/n9c14881ae9f8"},
  {"title": "黒の舟唄と夫婦のあり方　男と女のすれ違い", "url": "https://note.com/yamaneko6621/n/n71832049e7b2"},
  {"title": "優秀な管理職のあなたが休日のリビングで犯している致命的なミス", "url": "https://note.com/mywife_strategy/n/n4d1685458117"},
  {"title": "第2章『妻との対決：真実と嘘の境界線で』9", "url": "https://note.com/yamaneko6621/n/nd26e1039864e"},
  {"title": "モラハラ、フキハラ。どこで何してるかわからない夫。", "url": "https://note.com/hip_flea7043/n/n30847b311394"},
  {"title": "夫はキチガイかもしれない", "url": "https://note.com/hip_flea7043/n/n68c2f3556555"},
  {"title": "人妻と風俗でプレイできない男", "url": "https://note.com/leal_worm5781/n/n8d59892820ad"},
  {"title": "警察が来た", "url": "https://note.com/hip_flea7043/n/n0de31b1406d1"},
  {"title": "レスられ妻の葛藤　「私を見て…」", "url": "https://note.com/brisk_clam1443/n/neb9526d14fde"},
  {"title": "彼氏に、風俗を使ったことを打ち明けた", "url": "https://note.com/like_yeti4570/n/n35e8f0de275a"},
  {"title": "彼氏にレス問題を突きつけよう。", "url": "https://note.com/like_yeti4570/n/n0d4b459ba2c6"},
  {"title": "はじめまして、咲です。", "url": "https://note.com/sssss_mevius/n/n5ae11a05416c"},
  {"title": "坂口恭平さんの文章を読むと涙が出る", "url": "https://note.com/like_yeti4570/n/n811ad2a978c2"},
  {"title": "【実証実験】見慣れたリビングに背徳感を持ち込んだ結果", "url": "https://note.com/mywife_strategy/n/ne27a1cbe782e"},
  {"title": "はじめまして", "url": "https://note.com/19asami88/n/n712f5a639014"},
  {"title": "誘うのをやめた夜のこと", "url": "https://note.com/satoru_worries/n/nd561f5d2cf44"},
  {"title": "子どもと一緒に寝てる夫婦、営みどうしてる？我が家の限界", "url": "https://note.com/tasty_raven6850/n/nb04cf972ca56"},
  {"title": "レスになったあの瞬間", "url": "https://note.com/19asami88/n/n6a990fe1c3dd"},
  {"title": "不妊治療を諦めた日のこと", "url": "https://note.com/satoru_worries/n/n4705940dadb0"},
  {"title": "【感謝】感謝祭ありがとうございました♥️25,000の愛を力に変えて……………", "url": "https://note.com/rrkkm_mkkrr/n/n29a0a8f5448a"},
  {"title": "妻を拒否する夫の本音｜セックスレスの本当の理由", "url": "https://note.com/bmwi7m70/n/nac27578119ab"},
  {"title": "アラフォー新婚生活雑感。", "url": "https://note.com/m_giant/n/n91abb4e22de9"},
  {"title": "妻の笑顔が消えた日のこと、ずっと話せなかった。", "url": "https://note.com/tumawin_papakun/n/na00b325e75c8"},
  {"title": "フランス「夫婦にセックス義務なし」法が成立した背景", "url": "https://note.com/drneurosur/n/ncf9f9f756c15"},
  {"title": "ねぇ、これやると凄く良いの♡", "url": "https://note.com/nomu0707/n/n225bffed229a"},
  {"title": "家事育児フルコミット夫のレスられ物語～条件を満たしても戻らない愛～", "url": "https://note.com/dear_macaw7528/n/nce6a93bb2ebc"},
  {"title": "【易で占う】夫婦のセックスレス、3000年前の知恵が教える「修復への3ステップ」", "url": "https://note.com/renmyaku/n/n50a88798b663"},
  {"title": "2026.2.11 最高のセフレとなら暮らせるのか", "url": "https://note.com/relieve_you/n/na1cbcb1ecc6e"},
  {"title": "【回避型男子攻略】セックスレスより深刻な「義務セックス」の正体－彼が夜を「作業」にする心理と関係修復の設計図", "url": "https://note.com/ystnpsy/n/na9c659474841"},
  {"title": "【はじめてのnote】レスの私の自己紹介", "url": "https://note.com/futsuki31/n/n9d71c610805a"},
  {"title": "彼氏に別れ話をしてから日本の治安が悪くなっている①", "url": "https://note.com/like_yeti4570/n/n5c0f2774e0a3"}
];

const outputFile = 'C:\\Users\\user\\Desktop\\AI作業用フォルダ\\02_出力（AIの生成物）\\05-リサーチ・アイデア出し\\人気記事50件_内部見出し一覧.csv';

function fetchUrl(url) {
  return new Promise((resolve, reject) => {
    https.get(url, { headers: { 'User-Agent': 'Mozilla/5.0' } }, (res) => {
      let data = '';
      res.on('data', chunk => data += chunk);
      res.on('end', () => resolve(data));
    }).on('error', reject);
  });
}

async function main() {
  // Add BOM for Excel compatibility
  let csvContent = '\uFEFF"記事タイトル","記事URL","ページ内見出し"\n';
  
  for (let i = 0; i < articles.length; i++) {
    const art = articles[i];
    try {
      const html = await fetchUrl(art.url);
      const regex = /<h[23][^>]*>(.*?)<\/h[23]>/gis;
      let match;
      const headers = [];
      while ((match = regex.exec(html)) !== null) {
        let text = match[1].replace(/<[^>]+>/g, '').trim();
        // Ignore generic Note UI headings
        if (text && !text.includes('この記事が気に入ったら') && !text.includes('これもおすすめ')) {
          headers.push(text);
        }
      }
      const subheadings = headers.length > 0 ? headers.join(' / ') : '(見出しなし・日記形式)';
      const escapedTitle = art.title.replace(/"/g, '""');
      const escapedSubheadings = subheadings.replace(/"/g, '""');
      
      csvContent += `"${escapedTitle}","${art.url}","${escapedSubheadings}"\n`;
      console.log(`[${i+1}/50] OK -> ${art.title} (${headers.length} headings)`);
    } catch (err) {
      console.log(`[${i+1}/50] Error -> ${art.title}: ${err.message}`);
      csvContent += `"${art.title.replace(/"/g, '""')}","${art.url}","(取得エラー)"\n`;
    }
    // Polite delay for the server
    await new Promise(resolve => setTimeout(resolve, 200));
  }
  
  fs.writeFileSync(outputFile, csvContent, 'utf-8');
  console.log("Process complete! File exported.");
}

main();
