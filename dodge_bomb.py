import os
import sys
import pygame as pg
import random
import time
WIDTH, HEIGHT = 1100, 650
os.chdir(os.path.dirname(os.path.abspath(__file__)))
DELTA={pg.K_UP:(0,-5),pg.K_DOWN:(0,+5),pg.K_LEFT:(-5,0),pg.K_RIGHT:(+5,0)}

def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")  
    bb_img=pg.Surface((20,20))
    pg.draw.circle(bb_img,(250,0,0),(10,10),10)
    bb_img.set_colorkey((0,0,0))
    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    bb_imgs, bb_accs = init_bb_imgs()
    kk_imgs = get_kk_imgs()
    kk_rct = kk_img.get_rect()
    bb_rct = bb_img.get_rect()
    kk_rct.center = 300, 200
    bb_rct.center =random.randint(0,WIDTH),random.randint(0,HEIGHT)
    clock = pg.time.Clock()
    tmr = 0
    vx=+5
    vy=-5
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return
        screen.blit(bg_img, [0, 0]) 
        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        for key,delta in DELTA.items():
            if key_lst[key]:
                sum_mv[0]+=delta[0]
                sum_mv[1]+=delta[1]
        kk_img = kk_imgs[tuple(sum_mv)]
        kk_rct.move_ip(sum_mv)
        screen.blit(kk_img, kk_rct)
        screen.blit(bb_img,bb_rct)
        kk_yoko, kk_tate = check_bound(kk_rct)
        if not kk_yoko:
            kk_rct.move_ip(-sum_mv[0], 0)
        if not kk_tate:
            kk_rct.move_ip(0,-sum_mv[1])
        
        if kk_rct.colliderect(bb_rct):
            gameover(screen)
            return
        avx = vx*bb_accs[min(tmr//500, 9)]
        avy = vy*bb_accs[min(tmr//500, 9)]
        bb_img = bb_imgs[min(tmr // 500, 9)]
        bb_rct.move_ip(avx, avy)
        bb_rct_center = bb_rct.center
        bb_rct.width = bb_img.get_rect().width
        bb_rct.height = bb_img.get_rect().height
        bb_rct.center = bb_rct_center
        bb_yoko, bb_tate = check_bound(bb_rct)
        if not bb_yoko:
            vx *= -1
        if not bb_tate:
            vy *= -1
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
    こうかとんと爆弾が衝突したら呼び出す 
    """
   
    game = pg.Surface((WIDTH, HEIGHT))
    game.fill((0, 0, 0))    
    game.set_alpha(200)  
    

    fonto = pg.font.Font(None, 80)
    txt = fonto.render("GameOver", True, (255, 255, 255))
    
   
    txt_rect = txt.get_rect(center=(WIDTH // 2, HEIGHT // 2))
    game.blit(txt, txt_rect)
    
    kknaki_img = pg.image.load("fig/8.png")
    game.blit(kknaki_img, [txt_rect.left - 90, txt_rect.top - 10]) 
    game.blit(kknaki_img, [txt_rect.right + 30, txt_rect.top - 10]) 
    
    screen.blit(game, [0, 0])
    
    pg.display.update()
    time.sleep(5)
def get_kk_imgs() -> dict[tuple[int,int],pg.Surface]:
    """
    引数:なし
    戻り値:移動量タプルと対応する画像Surfaceの辞書
    移動量タプルと対応する画像Surfaceの辞書を返す関数
    """
    kkkaiten_img0 = pg.image.load("fig/3.png")
    kkkaiten_img1 = pg.transform.flip(kkkaiten_img0,True,False)
    kk_dict = {
        ( 0,  0): pg.transform.rotozoom(kkkaiten_img0,   0, 0.9),  
        (-5,  0): pg.transform.rotozoom(kkkaiten_img0,   0, 0.9),  
        (-5, -5): pg.transform.rotozoom(kkkaiten_img0, -45, 0.9),  
        ( 0, -5): pg.transform.rotozoom(kkkaiten_img1,  90, 0.9),  
        (+5, -5): pg.transform.rotozoom(kkkaiten_img1,  45, 0.9),  
        (+5,  0): pg.transform.rotozoom(kkkaiten_img1,   0, 0.9),  
        (+5, +5): pg.transform.rotozoom(kkkaiten_img1, -45, 0.9),  
        ( 0, +5): pg.transform.rotozoom(kkkaiten_img1, -90, 0.9),
        (-5, +5): pg.transform.rotozoom(kkkaiten_img0,  45, 0.9), 
    }
    return kk_dict
def init_bb_imgs() -> tuple[list[pg.Surface],list[int]]:
    bb_imgs=[]
    for r in range(1, 11):
        bb_img = pg.Surface((20*r, 20*r))
        bb_img.set_colorkey((0,0,0))
        pg.draw.circle(bb_img, (255, 0, 0), (10*r, 10*r), 10*r)
        bb_imgs.append(bb_img)
    bb_accs = [a for a in range(1, 11)]
    return bb_imgs,bb_accs

if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
