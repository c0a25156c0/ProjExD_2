import os
import random
import sys
import time
import pygame as pg

# 画面サイズの定数
WIDTH, HEIGHT = 1100, 650

# スクリプトのディレクトリに移動（画像読み込みのパスエラー防止）
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# 押下キーと移動量（x, y）の対応関係を表す辞書
DELTA = {
    pg.K_UP: (0, -5),
    pg.K_DOWN: (0, +5),
    pg.K_LEFT: (-5, 0),
    pg.K_RIGHT: (+5, 0)
}


def main() -> None:
    """ゲームのメインループを処理する関数"""
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    clock = pg.time.Clock()
    
    # 背景画像の読み込み
    bg_img = pg.image.load("fig/pg_bg.jpg")  
    
    # 初期化関数から爆弾とこうかとんの画像データを取得
    bb_imgs, bb_accs = init_bb_imgs()
    kk_imgs = get_kk_imgs()
    
    # こうかとんの初期設定
    kk_img = kk_imgs[(0, 0)]
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200
    
    # 爆弾の初期設定
    bb_img = bb_imgs[0]
    bb_rct = bb_img.get_rect()
    bb_rct.center = random.randint(0, WIDTH), random.randint(0, HEIGHT)
    
    # 爆弾の初期速度ベクトル
    vx, vy = +5, -5
    tmr = 0

    while True:
        # イベントキューの処理（終了検知）
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return
        
        # 背景の描画
        screen.blit(bg_img, [0, 0]) 
        
        # こうかとんの移動量の計算
        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        for key, delta in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += delta[0]
                sum_mv[1] += delta[1]
        
        # 移動量に応じたこうかとんの画像切り替えと移動
        kk_img = kk_imgs[tuple(sum_mv)]
        kk_rct.move_ip(sum_mv)
        
        # こうかとんの壁衝突判定と位置補正
        kk_yoko, kk_tate = check_bound(kk_rct)
        if not kk_yoko:
            kk_rct.move_ip(-sum_mv[0], 0)
        if not kk_tate:
            kk_rct.move_ip(0, -sum_mv[1])
        
        # こうかとんの描画
        screen.blit(kk_img, kk_rct)
        
        # こうかとんと爆弾の衝突判定
        if kk_rct.colliderect(bb_rct):
            gameover(screen)
            return
        
        # 時間経過（tmr）に応じた爆弾の加速・拡大処理
        idx = min(tmr // 500, 9)
        avx = vx * bb_accs[idx]
        avy = vy * bb_accs[idx]
        bb_img = bb_imgs[idx]
        
        # 爆弾の移動
        bb_rct.move_ip(avx, avy)
        
        # サイズ変更に伴う爆弾Rectのサイズ再設定（中心座標は維持）
        bb_rct_center = bb_rct.center
        bb_rct.width = bb_img.get_rect().width
        bb_rct.height = bb_img.get_rect().height
        bb_rct.center = bb_rct_center
        
        # 爆弾の壁衝突判定と跳ね返り処理
        bb_yoko, bb_tate = check_bound(bb_rct)
        if not bb_yoko:
            vx *= -1
        if not bb_tate:
            vy *= -1
            
        # 爆弾の描画
        screen.blit(bb_img, bb_rct)
        
        # 画面更新とフレームレート管理
        pg.display.update()
        tmr += 1
        clock.tick(50)


def check_bound(obj_rct: pg.Rect) -> tuple[bool, bool]:
    """
    引数：こうかとんRectかばくだんRect
    戻り値：タプル（横方向判定結果，縦方向判定結果）
    画面内ならTrue，画面外ならFalse
    """
    yoko, tate = True, True
    if obj_rct.left < 0 or WIDTH < obj_rct.right:
        yoko = False
    if obj_rct.top < 0 or HEIGHT < obj_rct.bottom:
        tate = False
    return yoko, tate


def gameover(screen: pg.Surface) -> None:
    """
    引数screen：描画対象のメイン画面Surface
    戻り値:なし
    こうかとんと爆弾が衝突したら、画面をブラックアウトしゲームオーバーを表示する
    """
    # 半透明の黒い画面を作成
    game = pg.Surface((WIDTH, HEIGHT))
    game.fill((0, 0, 0))    
    game.set_alpha(200)  
    
    # GameOverテキストの描画設定
    fonto = pg.font.Font(None, 80)
    txt = fonto.render("GameOver", True, (255, 255, 255))
    txt_rect = txt.get_rect(center=(WIDTH // 2, HEIGHT // 2))
    game.blit(txt, txt_rect)
    
    # 泣いているこうかとん（fig/8.png）をテキストの左右に配置
    kknaki_img = pg.image.load("fig/8.png")
    game.blit(kknaki_img, [txt_rect.left - 90, txt_rect.top - 10]) 
    game.blit(kknaki_img, [txt_rect.right + 30, txt_rect.top - 10]) 
    
    # スクリーンに適用して5秒間待機
    screen.blit(game, [0, 0])
    pg.display.update()
    time.sleep(5)


def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]:
    """
    引数:なし
    戻り値:移動量タプルと、それに対応する回転・反転済みのこうかとん画像Surfaceの辞書
    """
    kkkaiten_img0 = pg.image.load("fig/3.png")
    kkkaiten_img1 = pg.transform.flip(kkkaiten_img0, True, False)
    
    kk_dict = {
        (0, 0): pg.transform.rotozoom(kkkaiten_img0, 0, 0.9),  
        (-5, 0): pg.transform.rotozoom(kkkaiten_img0, 0, 0.9),  
        (-5, -5): pg.transform.rotozoom(kkkaiten_img0, -45, 0.9),  
        (0, -5): pg.transform.rotozoom(kkkaiten_img1, 90, 0.9),  
        (+5, -5): pg.transform.rotozoom(kkkaiten_img1, 45, 0.9),  
        (+5, 0): pg.transform.rotozoom(kkkaiten_img1, 0, 0.9),  
        (+5, +5): pg.transform.rotozoom(kkkaiten_img1, -45, 0.9),  
        (0, +5): pg.transform.rotozoom(kkkaiten_img1, -90, 0.9),
        (-5, +5): pg.transform.rotozoom(kkkaiten_img0, 45, 0.9), 
    }
    return kk_dict


def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
    """
    引数:なし
    戻り値:10段階のサイズ（半径）を持つ爆弾Surfaceのリストと、各段階の加速度エフェクト値のリストのタプル
    """
    bb_imgs = []
    for r in range(1, 11):
        bb_img = pg.Surface((20 * r, 20 * r))
        bb_img.set_colorkey((0, 0, 0))
        pg.draw.circle(bb_img, (255, 0, 0), (10 * r, 10 * r), 10 * r)
        bb_imgs.append(bb_img)
    bb_accs = [a for a in range(1, 11)]
    return bb_imgs, bb_accs


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
