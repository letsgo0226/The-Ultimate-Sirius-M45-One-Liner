import fitz, textwrap, json
from pathlib import Path
from film import rows,acts
assert len(rows)==90 and all(len(r)==4 for r in rows)
pairs={}
for i,s in enumerate(Path('pairs.txt').read_text().splitlines()):
    a,b,title=s.split()
    key='A'+''.join('ACGT'[(i>>j)&3] for j in (4,2,0))
    rev=key.translate(str.maketrans('ACGT','TGCA'))
    pairs[int(a)]=(key,int(b),title)
    pairs[int(b)]=(rev,int(a),title)
assert set(pairs)==set(range(1,91)) and len(set(v[0] for v in pairs.values()))==90
for n,(key,b,title) in pairs.items():
    assert pairs[b][1]==n and pairs[b][0]==key.translate(str.maketrans('ACGT','TGCA'))
Path('index.json').write_text(json.dumps(pairs,ensure_ascii=False,indent=2))
doc=fitz.open()
font=fitz.Font(fontfile='/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc')
ink=(.08,.15,.24)
rust=(.60,.25,.11)
def write(x,y,t,n=12,c=ink):
    p.insert_text((x,y),t,fontname='story',fontsize=n,color=c)
def new(head):
    global p
    p=doc.new_page(width=595,height=842)
    p.insert_font(fontname='story',fontbuffer=font.buffer)
    p.draw_rect(p.rect,color=None,fill=(.99,.98,.94))
    write(40,44,'YESTERDAY   /   2112                                      '+head,11,rust)
    p.draw_line((40,60),(555,60),color=rust)
    write(40,815,'戰爭結束的前一天     /     音樂繪本劇本                                      '+str(len(doc)).zfill(2),10,rust)
new('九章   /   九十場')
write(40,121,'戰爭結束的前一天',32)
p.insert_image(fitz.Rect(40,155,555,445),filename='page04.jpg')
for j,l in enumerate(['一張桌子減去四條腿，還剩什麼？','原創構想   石恆宇      /      劇本協作   ChatGPT','這是虛構的和平寓言。片中協議、期限和人物並非新聞或預測。','每場一分鐘。依序在第 0、20、40 秒揭示三行文字，讓配樂留出思考時間。','每場末尾的四個字母是虛構索引。翻到配對場次，再從那裡讀回來。','A 與 T 配對，C 與 G 配對。這是借用互補概念的閱讀遊戲。','第 04 場的桌子在第 90 場得到兩個世代共同寫下的答案。','片末附加場「哪一站？」供下一版配音與分鏡使用。']):
    write(40,490+j*36,l,13 if not j else 11.8)
for i in range(0,90,3):
    new('第 %02d 章   /   '%(i//10+1)+acts[i//10] if (i+2)//10==i//10 else '章間轉場')
    for j in range(3):
        n=i+j+1
        title,*lines=rows[n-1]
        y=100+j*238
        write(40,y,f'{n:02}    {title}',19)
        write(433,y,f'{(n-1)//60:02}:{(n-1)%60:02}:00',12,rust)
        for z,line in enumerate(lines):
            size=min(12.5,496/len(line))
            write(44,y+44+z*39,line,size)
        key,b,topic=pairs[n]
        write(44,y+170,f'{key}    /    {topic}    /    回讀第 {b:02} 場  {rows[b-1][0]}',11,rust)
        p.draw_line((40,y+193),(555,y+193),color=(.8,.78,.72))
new('附加場   /   接第 79 場')
write(40,109,'哪一站？',26)
for j,l in enumerate(['內景   洗衣店聽證會   日。遠端畫面停在一只空藥箱上。','奧蓮娜    和平這班車，開到哪一站啦？','父親    總站說，所有的藥都到了。','護士    等一下，總站不是本站。','眾人先笑。護士把鏡頭轉向只有三層空板的藥櫃。','瑪莉卡把同一批藥的編號和同一個截止時間寫在兩張票上。','白板    前提一。名冊裡每間診所都收到了這批藥。','白板    前提二。河畔診所在名冊裡。','白板    前提三。河畔診所已核實沒有收到這批藥。','列夫    照第一、二句，河畔診所收到了。照第三句，它沒有收到。','他把兩張車票放在同一條分支末端，畫上一個叉。','母親    要是只有電話打不通呢？','瑪莉卡    那就寫待查。沒接電話，不能算沒收到。','護士    名字填錯、批號不同，也都得再核對。','父親把「送達」改成「抵達區公所」，在下一格留出村診所的簽名欄。','三天後。護士簽字。奧蓮娜撕下一張車票，對著鏡頭輕輕打孔。','奧蓮娜    這一站，到了。下一站還有人在等。','剪接指示    打孔聲接回音樂盒的第四個音，轉到第 80 場。']):
    write(40,157+34*j,l,11.6,rust if j in [0,6,7,8,17] else ink)
new('附加場   /   閱覽室的思想實驗')
write(40,109,'一封讀不完的信',26)
for j,l in enumerate(['內景   二一一二年，閉館前。芥末趴在退書口，一封信還在機器裡。','瑪莉卡    剛才你在樹枝上打了叉，這台讀信機怎麼還在轉？','列夫    我關掉的是一種說法。馬達又沒上過邏輯課。','瑪莉卡    那做個小館員吧。每次讀信前，先問它最後讀不讀得完。','列夫    這幾張車票，可以。妳是說，任何程式讀任何信，它都答得對？','瑪莉卡點頭。列夫在紙上畫出一位戴圓眼鏡的館員。','列夫    假設這位館員總能在有限時間內正確回答「會停」或「不會停」。','列夫    有個愛唱反調的讀者，拿到一個程式，就問館員：','讀者    這個程式如果讀到它自己的文字，最後會不會停？','列夫    館員答會，讀者就一直讀。館員答不會，讀者就立刻停。','瑪莉卡    等一下。要是這位讀者自己也是一個程式呢？','列夫把讀者的程式抄到卡片上，再把卡片交到讀者自己手裡。','瑪莉卡    答會，它就不停。答不會，它又停了。','列夫    所以，保證每次都答對的那位館員，不可能存在。','牆鐘敲了六下。讀信機吐出退書單。芥末醒了。','瑪莉卡    這一封倒是讀完了。','列夫    對。這一封。','畫面淡出。留一拍，讓觀眾分清「不能普遍預判」與「這一次不會停止」。']):
    write(40,157+34*j,l,11.6,rust if j in (0,7,8,9,17) else ink)
new('附加場   /   櫻花樹下')
write(40,109,'在愛與不愛之間',26)
for j,l in enumerate(['外景   梨樹旁的櫻花樹   傍晚。芥末趴在兩張借書證中間。','瑪莉卡    我一聽見「在愛與不愛之間」，就想到你那棵樹。','列夫    哪一棵？','瑪莉卡    會把矛盾的樹枝畫上叉的那棵。','列夫在兩張紙上分別寫下「愛」與「不愛」。風把它們吹到兩根枝頭。','列夫    如果我說「也許愛，也許不愛」，妳會把兩根樹枝剪掉嗎？','瑪莉卡    不會。我還在想。','列夫    如果我昨天愛，今天不愛呢？','瑪莉卡    那你得拿兩張日曆來。','列夫    如果是同一個人，同一個時刻，同一種意思，兩句都算真呢？','瑪莉卡把兩張紙夾到同一根樹枝上，在下面畫了一個叉。','風還在吹。芥末翻了個身。','瑪莉卡    我知道哪個說法站不住了。可我還不知道你愛不愛。','列夫    這個問題，妳得問我。','導演註    讓鏡頭留在兩人之間。樹枝沒有折斷。','論證檢驗    若愛就願意聽。她愛。故她願意聽。','反例測試    同時假定兩個前提和「她不願意聽」，所有分支都封閉。','這只能證明推論形式有效。「若愛就願意聽」仍是人物可以質疑的前提。']):
    write(40,157+34*j,l,11.6,rust if j in (0,14,15,16,17) else ink)
new('導演筆記   /   第 39、68、76 場')
write(40,109,'Jane Eyre 是一個信號',25)
for j,l in enumerate(['瑪莉卡與列夫的約定很簡單。聽到「一定」，先把書籤翻過來。','第 39 場    38 分 00 秒    愛與留下','瑪莉卡在「一定」兩旁剪下兩道小口。這兩個字從句子裡鬆開了。','讓書籤帶走的是「一定」，而不是「愛」。','第 68 場    67 分 00 秒    傾聽與同意','同一張書籤，翻面寫著「同意」。列夫取下孩子的畫。','他不必猜孩子的心思。他可以再問一次。','第 76 場    75 分 00 秒    愛國與仇恨','畫面留給空椅子。老師問，愛自己的國家是否就得恨別國的孩子。','這次不再出現書籤。觀眾替她翻面。','邏輯旁註','若愛就一定留下。她愛。因此她留下。這個推論形式有效。','簡愛的選擇質疑的是第一項前提。她可以仍然愛他，同時選擇離開。','一個反例足以質疑「一定」，卻不會替任何人決定下一步。','閱讀參照    Charlotte Brontë, Jane Eyre (1847), Chapter XXVII.','本片對話為原創，並非小說引文。']):
    write(40,157+37*j,l,12,rust if j in (1,4,7,10,14) else ink)
doc.save('Yesterday-2112-Jane.pdf',garbage=4,deflate=True)
