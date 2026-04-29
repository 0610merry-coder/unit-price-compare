// Train Select — 実機スクショに合わせて「風景入り横長イラスト」カードへ
function TrainSelectScreen() {
  const trains = [
    { name: 'ハヤブサ',       type: 'hayabusa',     sym: '#0D9A73' },
    { name: 'ひのとり',       type: 'hinotori',     sym: '#AE1D2B' },
    { name: 'ラビュー',       type: 'laview',       sym: '#E8C96A' },
    { name: 'こまち',         type: 'komachi',      sym: '#E84D56' },
    { name: 'とうぶ',         type: 'tobu',         sym: '#2B67B8' },
    { name: 'ドクターイエロー', type: 'doctorYellow', sym: '#F1D530' },
  ];
  const [selected, setSelected] = React.useState(0);
  return (
    <div style={{
      width: '100%', height: '100%', background: '#F8F1DF',
      boxSizing: 'border-box',
      fontFamily: '"M PLUS Rounded 1c", system-ui, sans-serif',
      position: 'relative', overflow: 'hidden',
      display: 'flex', flexDirection: 'column',
    }}>
      {/* 上部ヘッダー（クリーム帯） */}
      <div style={{
        background: '#F8DEA9', padding: '60px 16px 14px',
        display: 'flex', alignItems: 'center', gap: 10,
      }}>
        <div style={{
          width: 40, height: 40, borderRadius: 20,
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          fontSize: 22, color: '#2D4A7B', fontWeight: 900,
        }}>←</div>
        <div style={{
          flex: 1, textAlign: 'center', fontSize: 18, fontWeight: 800, color: '#2D4A7B',
        }}>でんしゃを えらぼう</div>
        <div style={{ width: 40 }}/>
      </div>

      {/* サブタイトル */}
      <div style={{
        padding: '14px 18px 8px', fontSize: 22, fontWeight: 900, color: '#1A2740',
      }}>
        すきな でんしゃを えらんでね
      </div>

      {/* グリッド（全6車種を表示・縦スクロール） */}
      <div style={{
        flex: 1, padding: '6px 14px 10px', overflowY: 'auto',
        display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12, alignContent: 'start',
      }}>
        {trains.map((t, i) => (
          <SceneTrainCard key={i} {...t}
            selected={i===selected}
            onClick={()=>setSelected(i)}/>
        ))}
      </div>

      {/* モード選択 */}
      <div style={{
        padding: '0 14px 22px', display: 'flex', gap: 10,
      }}>
        <ModePill label="かんたんモード" icon="🌟" bg="#FFB347" shadow="#D1791F" sel/>
        <ModePill label="リアルモード"   icon="🚦" bg="#3A6FB8" shadow="#1E4A85"/>
      </div>
    </div>
  );
}

// 風景枠 + 電車
function SceneTrainCard({ name, type, sym, selected, onClick }) {
  return (
    <div onClick={onClick} style={{
      background: '#fff', borderRadius: 22, padding: 8,
      boxShadow: selected
        ? `0 0 0 3px ${sym}, 0 4px 0 rgba(0,0,0,0.08)`
        : '0 4px 0 rgba(0,0,0,0.08)',
      display: 'flex', flexDirection: 'column', gap: 6,
      transition: 'transform 0.2s',
      transform: selected ? 'translateY(-2px)' : 'none',
    }}>
      {/* 風景ステージ */}
      <div style={{
        position: 'relative', width: '100%', aspectRatio: '1 / 1',
        borderRadius: 16, overflow: 'hidden',
        background: 'linear-gradient(180deg, #BFE5F7 0%, #DFF2FB 60%, #A8D98C 60%, #7FBE62 100%)',
      }}>
        {/* 雲 */}
        <div style={{ position: 'absolute', top: '10%', left: '10%', width: 18, height: 9, background: '#fff', borderRadius: 10 }}/>
        <div style={{ position: 'absolute', top: '8%', left: '22%', width: 14, height: 7, background: '#fff', borderRadius: 8 }}/>
        <div style={{ position: 'absolute', top: '12%', left: '34%', width: 16, height: 8, background: '#fff', borderRadius: 9 }}/>
        <div style={{ position: 'absolute', top: '9%', right: '10%', width: 16, height: 8, background: '#fff', borderRadius: 9 }}/>
        {/* 太陽 */}
        <div style={{
          position: 'absolute', top: '10%', right: '18%', width: 14, height: 14,
          borderRadius: 7, background: '#FFD25A', boxShadow: '0 0 10px rgba(255,200,80,0.7)',
        }}/>
        {/* 山 */}
        <div style={{
          position: 'absolute', bottom: '40%', left: '-5%', width: '50%', height: '18%',
          background: '#8FB58C', clipPath: 'polygon(0 100%, 50% 0, 100% 100%)', opacity: 0.85,
        }}/>
        <div style={{
          position: 'absolute', bottom: '40%', right: '-5%', width: '55%', height: '20%',
          background: '#8FB58C', clipPath: 'polygon(0 100%, 55% 10%, 100% 100%)', opacity: 0.85,
        }}/>
        {/* 線路（茶） */}
        <div style={{ position: 'absolute', bottom: '12%', left: 0, right: 0, height: '4%', background: '#6B4A2B' }}/>
        {/* 枕木 */}
        {[0,1,2,3,4,5,6].map(i => (
          <div key={i} style={{
            position: 'absolute', bottom: '4%', left: `${i*15}%`,
            width: '9%', height: '8%', background: '#8C6A45', borderRadius: 1,
            transform: 'skewX(-15deg)',
          }}/>
        ))}
        {/* 電車 */}
        <div style={{
          position: 'absolute', bottom: '25%', left: '50%', transform: 'translateX(-50%)',
          width: '88%',
        }}>
          <window.TrainArt type={type} width={140}/>
        </div>
        {/* 選択丸 */}
        <div style={{
          position: 'absolute', top: 8, right: 8, width: 18, height: 18, borderRadius: 10,
          background: selected ? sym : 'transparent',
          border: selected ? `2px solid ${sym}` : '2px solid rgba(255,255,255,0.9)',
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          color: '#fff', fontSize: 12, fontWeight: 900,
        }}>{selected ? '✓' : ''}</div>
      </div>
      {/* 名前 */}
      <div style={{
        textAlign: 'center', fontSize: 17, fontWeight: 900, color: '#1A2740', padding: '2px 0 4px',
      }}>{name}</div>
    </div>
  );
}

function ModePill({ label, icon, bg, shadow, sel }) {
  return (
    <div style={{
      flex: 1, height: 60, borderRadius: 30, background: sel ? bg : '#D6C9A9',
      boxShadow: sel ? `0 5px 0 ${shadow}` : '0 5px 0 rgba(0,0,0,0.12)',
      display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 6,
      color: sel ? '#fff' : 'rgba(74,56,27,0.5)',
      fontSize: 17, fontWeight: 900,
    }}>
      {sel && <span style={{ fontSize: 20 }}>{icon}</span>}{label}
    </div>
  );
}
window.TrainSelectScreen = TrainSelectScreen;
