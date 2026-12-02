"""The story: five parts and two endings. Each chapter is an async function."""
import pygame
import font as FONT
import engine as E
from engine import (G, R, P, C, W, H, SW, SH, UI, L, tr, say, talk, choose, wait, tween, fade_to, fx_to,
                    title_card, explore, run_scene, Scene, drain, charge, set_battery, set_clock, save_game,
                    save_settings, clamp, lerp, ease, rnd, panel, spawn, gather)
from art import (cached, grad_v, soft_glow, person, LOOK, lotus_icon, star_icon, berry_icon, draw_watch, frag_icon,
                 outlined)


from world import (draw_room, room_light, draw_street, make_peds, upd_peds, draw_peds, draw_office, yard_base)
from dream import hub, FRAG_GAMES, FinalPhoto, class_photo, epilogue, hallway

ME = L('Me', 'Tôi')


def AUp(name, arg=None):
    E.AU.play(name, arg)


def H_(x, y, w, h, label, act=None, **kw):
    d = dict(x=x, y=y, w=w, h=h, label=label, act=act)
    d.update(kw)
    return d


# ======================= PART 1 — A Usual Day =======================
async def chapter1():
    st = G.state
    G.hud['show'] = False
    G.hud['frags'] = False
    G.fade['col'] = '#000'
    E.AU.stop_music()
    E.AU.rain(False)
    G.fx['rain'] = 0
    await title_card(L('A Usual Day', 'Một ngày bình thường'), L('Chapter 1', 'Chương 1'))
    set_battery(53)
    G.hud['shown'] = 53
    set_clock('7:00 AM')

    room = dict(inBed=True, light=False, clockOff=False, dressed=False, doorOpen=False, eyesOpen=False, ready=False)

    async def a_blanket(sc):
        AUp('step')
        room['inBed'] = False
        sc.px = 60
        sc.facing = 1
        await say(L("Okay. Okay. I'm up.", 'Rồi. Rồi. Dậy đây.'))

    async def a_clock(sc):
        room['clockOff'] = True
        AUp('click')
        await say(L('Beat it again. One less noise in the world.', 'Lại thắng nó lần nữa. Bớt được một tiếng ồn trên đời.'))

    async def a_window(sc):
        room['window'] = True
        await say(L("The sky hasn't decided what colour it wants to be today.", 'Bầu trời vẫn chưa quyết định hôm nay sẽ mang màu gì.'))

    async def a_dress(sc):
        c = await choose([L('Grey shirt', 'Áo xám'), L('The other grey shirt', 'Cái áo xám còn lại')], L('What to wear...', 'Mặc gì đây...'))
        room['dressed'] = True
        AUp('step')
        await say(L('Grey it is. Same as always.', 'Áo xám. Như mọi khi.') if c == 0 else L("Bold choice. ...It's the same shirt.", 'Lựa chọn táo bạo. ...Thật ra cũng là cái áo đó.'))

    async def a_light(sc):
        room['light'] = True
        AUp('switch')
        await say(L('The light is the same colour as yesterday.', 'Ánh đèn vẫn cùng màu với hôm qua.'))

    async def a_laptop(sc):
        room['laptop'] = True
        await say(L('No time. Later.', 'Không có thời gian. Để tối.'))

    async def a_door(sc):
        if not room['dressed']:
            await say(L("I can't go out in a T-shirt. Not to that office.", 'Không thể ra ngoài với cái áo thun này. Nhất là tới cái văn phòng đó.'))
            return
        room['doorOpen'] = True
        AUp('door')
        await say(L('Here we go. Again.', 'Đi thôi. Lại nữa.'))
        sc.end()

    async def intro(sc):
        await wait(0.6)
        for _ in range(4):
            AUp('tick')
            await wait(0.5)
        G.caption = dict(big='7:00 AM', small=L('Battery: 53%', 'Pin: 53%'), a=0.0)
        await tween(0.8, lambda k: G.caption.__setitem__('a', k))
        await wait(1.6)
        await tween(0.6, lambda k: G.caption.__setitem__('a', 1 - k))
        G.caption = None
        E.AU.music('real')
        await fade_to(0, 1.6)
        G.hud['show'] = True
        await say(L('The alarm will ring in a minute. It always does.', 'Một phút nữa chuông báo thức sẽ reo. Ngày nào cũng vậy.'))
        room['eyesOpen'] = True
        await say(L("And I'm awake before it. Again.", 'Và mình lại tỉnh trước nó. Lần nữa.'))
        await say(L("Battery 53%. Everything I do today costs a little. Choose carefully... or don't. It's always the same.", 'Pin 53%. Mỗi việc hôm nay đều tốn một chút. Chọn cẩn thận... hoặc không. Ngày nào cũng như nhau.'))
        room['ready'] = True

    up = lambda sc: not room['inBed']
    await explore(dict(
        width=W, floorY=150, startX=60,
        draw=lambda a, cam, sc: draw_room(a, 'dawn', room),
        drawFront=lambda a, cam, sc: room_light(a, 'dawn', room),
        hidePlayer=lambda sc: room['inBed'],
        look=lambda sc: {} if room['dressed'] else dict(top='#c9c5bd'),
        hotspots=[
            H_(26, 116, 78, 24, L('Pull off the blanket', 'Kéo chăn ra'), a_blanket, cost=2, noWalk=True, show=lambda sc: room['inBed'] and room['ready']),
            H_(108, 120, 18, 14, L('Turn off the alarm', 'Tắt báo thức'), a_clock, cost=1, show=lambda sc: up(sc) and not room['clockOff']),
            H_(128, 34, 60, 62, L('Look outside', 'Nhìn ra ngoài'), a_window, cost=1, at=158, show=lambda sc: up(sc) and not room.get('window')),
            H_(250, 76, 32, 74, L('Get dressed', 'Thay đồ'), a_dress, cost=1, show=lambda sc: up(sc) and not room['dressed']),
            H_(282, 106, 8, 14, L('Turn on the light', 'Bật đèn'), a_light, cost=1, at=278, show=lambda sc: up(sc) and not room['light']),
            H_(204, 116, 30, 12, L('Laptop', 'Laptop'), a_laptop, show=lambda sc: up(sc) and not room.get('laptop')),
            H_(292, 90, 22, 60, L('Leave for work', 'Đi làm'), a_door, cost=lambda sc: 2 if room['dressed'] else 0, at=300, show=up),
        ],
        init=lambda sc: sc.run(intro)))
    await fade_to(1, 0.8)

    # --- the grey street ---
    set_clock('8:12 AM')
    peds = make_peds('day', 9)

    async def a_poster(sc):
        await say(L('"BE THE BEST VERSION OF YOU!" ...Which version is this one?', '"HÃY LÀ PHIÊN BẢN TỐT NHẤT CỦA BẠN!" ...Thế đây là phiên bản nào?'))

    async def a_sky(sc):
        sc.v['sky'] = True
        await say(L("Grey. Like a screen that's been left on too long.", 'Xám. Như một màn hình bị để sáng quá lâu.'))

    async def a_office(sc):
        AUp('door')
        sc.end()

    async def z1(sc):
        await say(L('Same street. Same people. Same faces I never really see.', 'Cùng con phố. Cùng những người đó. Cùng những gương mặt mình chưa bao giờ thật sự nhìn thấy.'))

    async def z2(sc):
        await say(L('Everyone walks fast. Nobody looks up.', 'Ai cũng đi thật nhanh. Không ai ngẩng đầu lên.'))

    async def fadein(sc):
        await fade_to(0, 1)

    def street_draw(a, cam, sc):
        draw_street(a, cam, 'day')
        draw_peds(a, cam, peds)
    await explore(dict(
        width=640, floorY=153, startX=16, walkDrain=110, maxX=612,
        draw=street_draw, update=lambda dt, sc: upd_peds(peds, dt),
        hotspots=[
            H_(316, 108, 18, 28, L('Read the poster', 'Đọc tấm áp phích'), a_poster),
            H_(430, 4, 60, 70, L('Look up at the sky', 'Ngước nhìn trời'), a_sky, cost=1, at=460, show=lambda sc: not sc.v.get('sky')),
            H_(594, 110, 32, 30, L('Go into the office', 'Vào văn phòng'), a_office, at=610),
        ],
        zones=[dict(x=30, act=z1), dict(x=200, act=z2)],
        init=lambda sc: sc.run(fadein)))
    await fade_to(1, 0.8)

    # --- the office ---
    set_clock('9:00 AM')
    off = dict(tasks=0, working=False)
    WORK = [('11:30 AM', L('Spreadsheet. Email. Spreadsheet. Email.', 'Bảng tính. Email. Bảng tính. Email.')),
            ('2:00 PM', L('A meeting about the next meeting.', 'Một cuộc họp để bàn về cuộc họp tiếp theo.')),
            ('5:30 PM', L("Report done. Nobody will read it.", 'Xong báo cáo. Sẽ chẳng ai đọc nó.'))]

    async def a_work(sc):
        clock, line = WORK[off['tasks']]
        off['working'] = True
        if off['tasks'] == 0:
            await fade_to(1, 0.4)
            inbox = run_scene(InboxSort())
            await fade_to(0, 0.4)
            await inbox
            await fade_to(1, 0.4)
            G.scene = sc  # run_scene replaced the office; put it back
            await fade_to(0, 0.4)
        elif off['tasks'] == 1:
            await say(L('The meeting. Someone asks if everyone is aligned.', 'Cuộc họp. Ai đó hỏi mọi người đã thống nhất chưa.'))
            c = await choose([L('Nod', 'Gật đầu'), L('Nod with conviction', 'Gật đầu thật dứt khoát')], L('Everyone looks at me.', 'Mọi người nhìn mình.'))
            await say(L('They nod back. Nobody knows what we agreed on.', 'Họ gật lại. Chẳng ai biết cả phòng vừa đồng ý điều gì.') if c == 0 else
                      L('Too much conviction. Now I run the next meeting.', 'Dứt khoát quá. Giờ mình phải chủ trì cuộc họp tới.'))
        else:
            await fade_to(0.85, 0.5)
            for _ in range(8):
                AUp('type')
                await wait(0.1 + rnd(0, 0.1))
            await fade_to(0, 0.5)
        set_clock(clock)
        AUp('tick')
        await wait(0.5)
        off['working'] = False
        off['tasks'] += 1
        await say(line)
        if off['tasks'] == 3:
            set_clock('6:30 PM')
            await say(L("6:30 PM. That's it. That's the day.", '6:30 tối. Hết rồi. Một ngày chỉ có vậy.'))
            set_battery(clamp(st['battery'], 10, 15))

    COW = L('Coworker', 'Đồng nghiệp')

    async def a_cow(sc):
        sc.v['cow'] = True
        await talk([(COW, L('Morning.', 'Chào.')), (ME, L('...Morning.', '...Chào.')), (COW, L('Another day, huh.', 'Lại một ngày nữa, ha.')), (ME, L('Another day.', 'Lại một ngày nữa.'))])

    async def a_coffee(sc):
        AUp('pick')
        await say(L('+0%. Coffee stopped working on me years ago.', '+0%. Cà phê hết tác dụng với mình từ lâu rồi.'))

    async def a_plant(sc):
        await say(L('It used to be green. I think.', 'Hình như nó từng có màu xanh.'))

    async def a_home(sc):
        AUp('door')
        set_battery(clamp(st['battery'], 10, 15))
        sc.end()

    async def office_intro(sc):
        await fade_to(0, 1)
        await say(L('The office. No windows. No clocks except that one. Nobody looks at it either.', 'Văn phòng. Không cửa sổ. Không có đồng hồ nào ngoài cái kia. Cũng chẳng ai nhìn nó.'))
        await say(L('A sticky note on my screen: "Report by 5."', 'Một tờ giấy nhớ trên màn hình: "Nộp báo cáo trước 5 giờ."'))
    await explore(dict(
        width=W, floorY=152, startX=300, facing=-1,
        draw=lambda a, cam, sc: draw_office(a, off),
        hotspots=[
            H_(140, 98, 44, 26, L('Work', 'Làm việc'), a_work, cost=8, at=160, show=lambda sc: off['tasks'] < 3),
            H_(64, 84, 22, 20, L('Say good morning', 'Chào buổi sáng'), a_cow, cost=1, at=76, show=lambda sc: not sc.v.get('cow')),
            H_(10, 104, 24, 46, L('Coffee', 'Cà phê'), a_coffee, at=30),
            H_(244, 112, 16, 30, L('The plant', 'Chậu cây'), a_plant),
            H_(290, 88, 24, 62, L('Go home', 'Về nhà'), a_home, at=300, cost=2, show=lambda sc: off['tasks'] >= 3),
        ],
        init=lambda sc: sc.run(office_intro)))
    await fade_to(1, 1)


MAILS = [
    L('RE: RE: RE: Weekly report', 'RE: RE: RE: Báo cáo tuần'),
    L('Reminder: the meeting about meetings', 'Nhắc lịch: cuộc họp bàn về các cuộc họp'),
    L('Your parcel is delayed (again)', 'Đơn hàng của bạn bị trễ (lần nữa)'),
    L('Team lunch? (cancelled)', 'Ăn trưa cả team? (đã huỷ)'),
    L('Please fill in the form about forms', 'Vui lòng điền biểu mẫu về các biểu mẫu'),
    L('Class 9/1 group: 1 new message', 'Nhóm lớp 9/1: 1 tin nhắn mới'),
]


class InboxSort(Scene):
    """Office work turn 1: file six emails. Every answer is accepted; the last mail is the point."""

    def init(self):
        self.i = 0

    def draw(self, a):
        R(a, 0, 0, W, H, '#20232e')
        R(a, 40, 14, 240, 150, '#cfd3da'); R(a, 42, 16, 236, 146, '#eef0f3'); R(a, 42, 16, 236, 12, '#55617e')
        for k in range(len(MAILS)):
            y = 34 + k * 20
            R(a, 50, y, 220, 16, '#dfe3e8' if k < self.i else ('#ffffff' if k == self.i else '#f4f5f7'))
            if k == self.i:
                R(a, 50, y, 3, 16, '#e0a84a')

    def draw_ui(self, s):
        FONT.draw(s, tr(L('Inbox', 'Hộp thư')), 96, 36, C('#f4f1ea'), 2)
        for k, m in enumerate(MAILS):
            y = (34 + k * 20) * 2
            FONT.draw(s, tr(m), 112, y + 11, C('#9aa0ab') if k < self.i else C('#2a2c38'), 1)
        h = tr(L('Left: archive   Right: delete', '← lưu trữ   → xoá')) if self.i < len(MAILS) else tr(L('Done', 'Xong'))
        E.NUI.hint_bar(s, 1, h)

    def pick(self, keep):
        if self.i >= len(MAILS) or G.dlg:
            return
        AUp('swap' if keep else 'click')
        self.i += 1
        if self.i == len(MAILS):
            spawn(self.finish(keep))

    async def finish(self, keep):
        if keep:
            await say(L('Class 9/1. I archived it without opening it. Like every time.', 'Nhóm lớp 9/1. Mình lưu trữ mà không mở. Như mọi lần.'))
        else:
            await say(L('Class 9/1. Deleted without opening. I did not even read who wrote.', 'Nhóm lớp 9/1. Xoá mà không mở. Còn chẳng đọc là ai nhắn.'))
        self.end()

    def key(self, k):
        if k in ('left', 'up'):
            self.pick(True)
        elif k in ('right', 'down', 'ok'):
            self.pick(False)

    def click(self, x, y):
        self.pick(x < W / 2)


class WindWatch(Scene):
    """Chapter 2: wind the old watch XYZ gave you. Left/right in turn (or click) turns the crown."""
    NEED = 8

    def init(self):
        self.turns = 0
        self.last = None
        self.t = 0.0
        self.crown = 0.0
        self.done = False

    def update(self, dt):
        self.crown = max(0.0, self.crown - dt * 4)
        if self.turns >= self.NEED:
            self.t += dt

    def draw(self, a):
        R(a, 0, 0, W, H, '#14161f')
        R(a, 100, 22, 120, 120, '#1c1f2b'); R(a, 102, 24, 116, 116, '#232736')
        draw_watch(a, 160, 86, self.t, self.turns >= self.NEED)
        cx = 160 + (1 if self.crown > 0.5 else 0)
        R(a, cx - 3, 50, 6, 4, '#e2bc6a')
        k = self.turns / self.NEED
        R(a, 110, 150, 100, 4, '#2e3244'); R(a, 110, 150, int(100 * k), 4, '#e2bc6a')

    def draw_ui(self, s):
        if self.turns < self.NEED:
            E.NUI.hint_bar(s, 1, tr(L('Left, right, left... to wind the crown', '← → ← ... xoay núm lên dây')))

    def turn(self, side):
        if self.turns >= self.NEED or G.dlg:
            return
        if side == self.last:
            return
        self.last = side
        self.turns += 1
        self.crown = 1.0
        AUp('tick')
        if self.turns == self.NEED:
            spawn(self.finish())

    async def finish(self):
        AUp('chime')
        await wait(0.8)
        await say(L('Tick. Tick. It runs. A watch this old should not run.', 'Tích. Tắc. Nó chạy rồi. Một chiếc đồng hồ cũ thế này lẽ ra không chạy được.'))
        self.end()

    def key(self, k):
        if k in ('left', 'right'):
            self.turn(k)
        elif k == 'ok':
            self.turn('right' if self.last == 'left' else 'left')

    def click(self, x, y):
        self.turn('left' if x < W / 2 else 'right')


MSG_PARTS = [
    [L('Congratulations!', 'Chúc mừng cậu nhé!'), L('Hey, long time no see.', 'Lâu rồi không gặp ha.'), L('Congrats on the wedding.', 'Chúc mừng đám cưới nha.')],
    [L('You look beautiful.', 'Cô dâu đẹp lắm.'), L('I still remember 9/1.', 'Mình vẫn nhớ lớp 9/1.'), L('Be happy, okay?', 'Sống thật vui nha.')],
]


class ComposeMessage(Scene):
    """Chapter 3: after the wedding photo, try to write her a message."""

    def init(self):
        self.lines = []
        self.state = None
        spawn(self.flow())

    async def flow(self):
        await fade_to(0, 0.6)
        await say(L('Her name is still in my contacts. The last message is from 2016.', 'Tên cô ấy vẫn nằm trong danh bạ. Tin nhắn cuối từ năm 2016.'))
        for opts in MSG_PARTS:
            c = await choose(opts, L('What do I write?', 'Viết gì đây?'))
            self.lines.append(opts[c])
            AUp('type')
        c = await choose([L('Send', 'Gửi'), L('Delete it all', 'Xoá hết')], L('My thumb stops over the button.', 'Ngón tay dừng trên nút gửi.'))
        G.state['sent_msg'] = c == 0
        if c == 0:
            self.state = 'sent'
            AUp('confirm')
            await say(L('Sent. ...Delivered. Not seen.', 'Đã gửi. ...Đã nhận. Chưa xem.'))
            await say(L('Of course. Tonight is her night.', 'Tất nhiên rồi. Tối nay là của cô ấy.'))
        else:
            self.lines = []
            self.state = 'deleted'
            AUp('drain')
            await say(L('I delete it, one letter at a time. Like every time.', 'Mình xoá từng chữ một. Như mọi lần.'))
        await fade_to(1, 0.6)
        self.end()

    def draw(self, a):
        R(a, 0, 0, W, H, '#0d0e14')
        R(a, 108, 8, 104, 164, '#22232c'); R(a, 112, 14, 96, 150, '#e9ecf1'); R(a, 112, 14, 96, 16, '#55617e')
        R(a, 118, 18, 8, 8, '#f2a6b8')
        R(a, 116, 36, 60, 14, '#d6dae2')  # the 2016 message
        if self.lines:
            h = 6 + 8 * len(self.lines)
            R(a, 204 - 82, 120 - h, 82, h, '#cfe3cf' if self.state == 'sent' else '#ffffff')
        R(a, 114, 146, 92, 14, '#ffffff'); R(a, 194, 148, 10, 10, '#55617e' if self.lines else '#b8bcc6')

    def draw_ui(self, s):
        FONT.draw(s, 'Christina', 260, 40, C('#f4f1ea'), 1)
        FONT.draw(s, '2016', 238, 76, C('#8a8e9a'), 1)
        FONT.draw(s, tr(L('see you in grade 10!', 'hẹn gặp ở lớp 10 nha!')), 238, 88, C('#3a3c48'), 1)
        h = 6 + 8 * len(self.lines)
        for i, ln in enumerate(self.lines):
            FONT.draw(s, tr(ln), (204 - 80) * 2, (120 - h + 4 + i * 8) * 2, C('#2a2c38'), 1)
        if self.state == 'sent':
            FONT.draw(s, tr(L('Delivered', 'Đã nhận')), 330, 244, C('#5a8a5a'), 1)


# ======================= PART 2 — The Encounter =======================
async def chapter2():
    st = G.state
    G.hud['show'] = False
    G.fade['col'] = '#000'
    if st['battery'] > 15:
        set_battery(14)
    await title_card(L('The Encounter', 'Cuộc gặp gỡ'), L('Chapter 2', 'Chương 2'))
    set_clock('7:04 PM')
    E.AU.music('night')
    E.AU.rain(True)
    G.fx['rain'] = 1
    ox = dict(x=470, state='walk', alpha=1.0, watch=False, t=0.0, named=False, lotusFree=False, given=False)
    lotus = []

    def xn():
        return 'XYZ' if ox['named'] else '???'

    def draw(a, cam, sc):
        draw_street(a, cam, 'night')
        x = int(round(ox['x'] - cam))
        s = ox['state']
        if s in ('walk', 'stand', 'leave'):
            o = dict(LOOK['xyz'])
            o.update(facing=-1, frame=0 if s == 'stand' else int(ox['t'] * 6) % 4, alpha=ox['alpha'], hold='#7a5a3a')
            person(a, x, 152, o)
        if s == 'fallen':
            o = dict(LOOK['xyz'])
            o.update(facing=-1, sit=True, eyesClosed=True, hold='#7a5a3a')
            person(a, x, 153, o)
        for l in lotus:
            if not l['got']:
                lotus_icon(a, int(round(l['x'] - cam)) - 3, 146)

    def front(a, cam, sc):
        if ox['watch']:
            R(a, 0, 0, W, H, 'rgba(8,10,20,0.6)')
            R(a, 110, 40, 100, 80, '#1c1f3b'); R(a, 112, 42, 96, 76, '#262a4d')
            draw_watch(a, 160, 82, G.t, False)

    def upd(dt, sc):
        ox['t'] += dt
        if ox['state'] == 'walk':
            ox['x'] -= 14 * dt
            if ox['x'] <= 330:
                ox['x'] = 330
                ox['state'] = 'stand'
        if ox['state'] == 'leave':
            ox['x'] -= 20 * dt

    async def a_help(sc):
        AUp('step')
        ox['state'] = 'stand'
        await talk([(xn(), L("Ah... thank you, young man. These old knees aren't what they used to be.", 'À... cảm ơn cậu. Đôi đầu gối già này không còn được như xưa nữa.')),
                    (ME, L('Are you hurt?', 'Ông có sao không ạ?')),
                    (xn(), L("Only my pride. But my lotuses... they're all over the street.", 'Chỉ mất mặt chút thôi. Nhưng mấy bông sen của ta... rơi khắp đường rồi.'))])
        ox['lotusFree'] = True

    def lotus_hot(i):
        async def act(sc):
            lotus[i]['got'] = True
            AUp('pick')
            if all(l['got'] for l in lotus):
                await say(L("That's all of them.", 'Nhặt đủ rồi.'))
                await say(L("...Lotuses. Funny, her name always made me think of lotuses. I haven't thought of that in years.", '...Hoa sen. Lạ thật, tên cô ấy lúc nào cũng làm mình nghĩ tới hoa sen. Lâu lắm rồi mới nhớ lại.'))
        return H_(lambda: lotus[i]['x'] - 5 if i < len(lotus) else -99, 140, 10, 14, L('Pick up the lotus', 'Nhặt bông sen'), act,
                  at=lambda: lotus[i]['x'] if i < len(lotus) else 0, range=10,
                  show=lambda sc: ox['lotusFree'] and i < len(lotus) and not lotus[i]['got'])

    async def a_give(sc):
        ox['given'] = True
        await talk([(xn(), L('You picked up every single one. Most people just walk past, you know.', 'Cậu nhặt lại từng bông một. Cậu biết không, hầu hết mọi người chỉ bước qua thôi.')),
                    (xn(), L('Here. For your kindness.', 'Này. Cảm ơn tấm lòng của cậu.'))])
        ox['watch'] = True
        AUp('chime')
        await talk([(ME, L("A pocket watch? There's a lotus on the lid.", 'Một chiếc đồng hồ quả quýt? Trên nắp có hình hoa sen.')),
                    (xn(), L('It can grant your deepest wish.', 'Nó có thể thực hiện điều ước sâu nhất của cậu.')),
                    (ME, L('(Sure it can.)', '(Ừ, chắc rồi.)')),
                    (xn(), L('When the night is darkest, it will remember for you.', 'Khi đêm tối nhất, nó sẽ nhớ thay cậu.'))])
        ox['watch'] = False
        await fade_to(1, 0.4)
        wind = run_scene(WindWatch())
        await fade_to(0, 0.4)
        await wind
        await fade_to(1, 0.4)
        G.scene = sc  # back to the street
        await fade_to(0, 0.4)
        sc.v['smile'] = True
        await say(L("I smile, say thanks, and put it in my pocket. I don't believe a word.", 'Mình mỉm cười, cảm ơn, rồi bỏ nó vào túi. Chẳng tin chút nào.'))
        charge(max(12, 27 - st['battery']))
        await say(L('Huh. I feel... a little lighter.', 'Ơ. Thấy... nhẹ người hơn một chút.'))
        sc.v['smile'] = False
        await talk([(ME, L("Sir, what's your name?", 'Ông ơi, ông tên gì ạ?')),
                    (xn(), L("Names? Call me X... Y... Z. Whatever you like. It doesn't matter.", 'Tên à? Cứ gọi ta là X... Y... Z. Gì cũng được. Không quan trọng đâu.'))])
        ox['named'] = True
        ox['state'] = 'leave'
        await tween(2.5, lambda k: ox.__setitem__('alpha', 1 - k))
        ox['state'] = 'gone'
        await say(L('...XYZ? When I look back, the street is empty.', '...XYZ? Khi mình quay lại, con phố đã trống trơn.'))

    async def a_home(sc):
        if ox['state'] != 'gone':
            await say(L("I can't just leave him there.", 'Không thể bỏ mặc ông ấy ở đó được.'))
            return
        AUp('door')
        sc.end()

    async def z_rain(sc):
        await say(L('Rain. Of course.', 'Mưa. Đương nhiên rồi.'))

    async def z_fall(sc):
        ox['state'] = 'fallen'
        ox['x'] = 326
        AUp('thud')
        G.fx['shake'] = 2
        await wait(0.25)
        G.fx['shake'] = 0
        for x in (292, 304, 352, 366, 380):
            lotus.append(dict(x=x, got=False))
        await wait(0.4)
        await say(L('Someone slipped. An old man, his basket of lotuses everywhere.', 'Có người trượt ngã. Một ông cụ, giỏ hoa sen văng tung toé.'))
        c = await choose([L('Help him', 'Giúp ông ấy'), L('Keep walking', 'Đi tiếp')], L('Everyone else just walks around him.', 'Mọi người khác chỉ đi vòng qua ông.'))
        if c == 1:
            await say(L("...My feet won't move. Not today. Fine.", '...Chân mình không chịu bước. Không phải hôm nay. Thôi được.'))

    async def intro(sc):
        await fade_to(0, 1.2)
        G.hud['show'] = True

    await explore(dict(
        width=640, floorY=153, startX=16, walkDrain=160, maxX=612,
        draw=draw, drawFront=front, update=upd,
        look=lambda sc: dict(smile=bool(sc.v.get('smile'))),
        hotspots=[H_(316, 120, 26, 32, L('Help him up', 'Đỡ ông ấy dậy'), a_help, cost=2, at=300, face=1, show=lambda sc: ox['state'] == 'fallen')]
        + [lotus_hot(i) for i in range(5)]
        + [H_(318, 120, 24, 32, L('Give back the lotuses', 'Trả lại hoa sen'), a_give, at=312, face=1,
              show=lambda sc: ox['state'] == 'stand' and ox['lotusFree'] and all(l['got'] for l in lotus) and not ox['given']),
           H_(594, 110, 32, 30, L('Go home', 'Về nhà'), a_home, at=610, show=lambda sc: ox['state'] in ('gone', 'walk'))],
        zones=[dict(x=30, act=z_rain), dict(x=236, act=z_fall)],
        init=lambda sc: sc.run(intro)))
    await fade_to(1, 1)
    E.AU.rain(False)
    G.fx['rain'] = 0


# ======================= PART 3 — Her Wedding =======================
def _post_grind(a, x, y):
    grad_v(a, x, y, 150, 74, ['#f2b07a', '#f6d0a0'])
    R(a, x + 40, y + 40, 70, 4, '#5a5a62'); R(a, x + 32, y + 30, 10, 24, '#3a3a42'); R(a, x + 108, y + 30, 10, 24, '#3a3a42')


def _post_sale(a, x, y):
    R(a, x, y, 150, 74, '#e85a5a'); R(a, x + 55, y + 20, 40, 44, '#f4f1ea'); R(a, x + 63, y + 12, 24, 4, '#f4f1ea')
    R(a, x + 63, y + 12, 3, 10, '#f4f1ea'); R(a, x + 84, y + 12, 3, 10, '#f4f1ea'); R(a, x + 65, y + 34, 20, 12, '#e85a5a')


def _post_cat(a, x, y):
    R(a, x, y, 150, 74, '#d8dce4'); R(a, x + 30, y + 30, 36, 26, '#e8a050'); R(a, x + 56, y + 20, 18, 16, '#e8a050')
    R(a, x + 57, y + 16, 4, 5, '#e8a050'); R(a, x + 69, y + 16, 4, 5, '#e8a050'); P(a, x + 61, y + 26, '#222222'); P(a, x + 68, y + 26, '#222222'); R(a, x + 96, y + 48, 34, 8, '#4a9a4a')


def _post_news(a, x, y):
    R(a, x, y, 150, 74, '#8a909c'); R(a, x, y + 44, 150, 30, '#4a4d55')
    for i in range(6):
        R(a, x + 6 + i * 25, y + 46 + (i % 2) * 12, 20, 9, ['#c84a4a', '#4a6ac8', '#e8e8e8'][i % 3])


def _post_wedding(a, x, y):
    grad_v(a, x, y, 150, 74, ['#f4e6d4', '#f0d8c0'])
    import math as _m
    for i in range(15):
        P(a, x + 4 + i * 10, y + 5 + round(_m.sin(i) * 2), ['#ffd75a', '#e0484a', '#5fbf6a'][i % 3])
    for i in range(7):
        R(a, x + 16 - i * 1.5, y + 18 + i * 6, i * 3 + 3, 6, '#3a7a4a')
    star_icon(a, x + 13, y + 11)
    her = LOOK['her']
    R(a, x + 66, y + 30, 24, 44, '#fbf8f2'); R(a, x + 64, y + 46, 28, 28, '#fbf8f2')
    R(a, x + 70, y + 14, 14, 15, her['skin']); R(a, x + 68, y + 11, 18, 5, her['hair']); R(a, x + 67, y + 13, 4, 22, her['hair']); R(a, x + 83, y + 13, 4, 22, her['hair'])
    R(a, x + 82, y + 10, 5, 3, '#58b368')
    R(a, x + 71, y + 19, 5, 3, '#3a2a2a'); R(a, x + 78, y + 19, 5, 3, '#3a2a2a'); P(a, x + 73, y + 20, '#2a1c1c'); P(a, x + 80, y + 20, '#2a1c1c')
    R(a, x + 75, y + 24, 3, 1, '#c05a50')
    lotus_icon(a, x + 70, y + 36, 2)
    R(a, x + 98, y + 24, 22, 50, '#2a2c38'); R(a, x + 101, y + 12, 14, 13, '#e0b48c'); R(a, x + 100, y + 10, 16, 5, '#222222'); R(a, x + 107, y + 26, 3, 10, '#f4f1ea')
    R(a, x + 124, y + 52, 26, 22, '#e8d8c8'); R(a, x + 127, y + 44, 20, 9, '#fbf8f2')
    for i in range(4):
        berry_icon(a, x + 127 + i * 5, y + 40)


POSTS = [
    dict(who='DailyGrind', txt=L('Rise and grind! Sleep is for the weak.', 'Dậy và cày thôi! Ngủ là dành cho kẻ yếu.'), img=_post_grind),
    dict(who='MegaDeals', txt=L("FLASH SALE: 70% off things you don't need.", 'SIÊU SALE: Giảm 70% những thứ bạn không cần.'), img=_post_sale),
    dict(who='CatClips', txt=L('Cat vs. cucumber, part 47.', 'Mèo đại chiến dưa leo, phần 47.'), img=_post_cat),
    dict(who='CityNews', txt=L('Traffic on the bridge enters its third hour.', 'Kẹt xe trên cầu bước sang giờ thứ ba.'), img=_post_news),
    dict(who='Class 9/1 ♥', txt=L('Congratulations to our classmate on her wedding! ♥', 'Chúc mừng đám cưới của bạn lớp mình! ♥'), img=_post_wedding),
]


class LaptopFeed(Scene):
    CX, CW = 85, 150

    def init(self):
        self.idx = 0
        self.off = 0.0
        self.lock = False
        self.mem = False
        self.mem_t = 0.0
        self.glitching = False
        self.imgs = []
        for p in POSTS:
            s = pygame.Surface((150, 74))
            p['img'](s, 0, 0)
            self.imgs.append(s)
        spawn(self.intro())

    async def intro(self):
        await fade_to(0, 0.6)
        await say(L('Scroll. Scroll. Nothing. Scroll.', 'Cuộn. Cuộn. Chẳng có gì. Cuộn.'))

    def update(self, dt):
        if self.glitching:
            self.mem_t -= dt
            if self.mem_t <= 0:
                self.mem = not self.mem
                self.mem_t = rnd(0.08, 0.25) if self.mem else rnd(0.15, 0.6)
                if self.mem:
                    AUp('glitch')
        else:
            self.mem = False

    def card_y(self, i):
        return 32 + (i - self.idx) * 140 + self.off

    def draw(self, a):
        cx, cw = self.CX, self.CW
        R(a, 0, 0, W, H, '#0d0e14'); R(a, 16, 6, 288, 164, '#22232c')
        R(a, 22, 12, 276, 152, '#dfe2e7'); R(a, 22, 12, 276, 12, '#55617e')
        R(a, 0, 172, W, 8, '#2c2d34')
        a.set_clip(pygame.Rect(22, 24, 276, 140))
        for i in range(max(0, self.idx - 1), min(len(POSTS) - 1, self.idx + 1) + 1):
            y = int(self.card_y(i))
            R(a, cx - 2, y - 2, cw + 4, 128, '#c8ccd4'); R(a, cx, y, cw, 124, '#ffffff')
            R(a, cx + 6, y + 5, 12, 12, '#f2a6b8' if i == 4 else '#9aa3b8')
            if i == 4 and self.mem:
                a.blit(class_photo(), (cx + 15, y + 22), (0, 0, 120, 74))
            else:
                a.blit(self.imgs[i], (cx, y + 22))
        a.set_clip(None)
        if self.mem:
            R(a, 0, 0, W, H, 'rgba(255,200,170,0.15)')

    def draw_ui(self, s):
        cx, cw = self.CX, self.CW
        FONT.draw(s, 'feed', (SW - FONT.width('feed', 2)) / 2, 30, C('#e8ecf4'), 2)
        s.set_clip(pygame.Rect(44, 48, 552, 280))
        for i in range(max(0, self.idx - 1), min(len(POSTS) - 1, self.idx + 1) + 1):
            y = int(self.card_y(i) * 2)
            FONT.draw(s, POSTS[i]['who'], (cx + 22) * 2, y + 14, C('#2a2c38'), 2)
            for k, ln in enumerate(FONT.wrap(tr(POSTS[i]['txt']), cw * 2 - 20, 1)):
                FONT.draw(s, ln, (cx + 5) * 2, y + 196 + k * 12, C('#3a3c48'), 1)
        s.set_clip(None)
        if not self.lock and not G.dlg:
            t = tr(L('[↓ / Click]  Scroll', '[↓ / Bấm]  Cuộn'))
            w = FONT.width(t, 2)
            panel(s, SW - w - 40, 300, w + 24, 26, False)
            FONT.draw(s, t, SW - w - 28, 309, UI['text'], 2)

    def scroll(self):
        if self.lock or G.dlg:
            return
        self.lock = True
        spawn(self._scroll())

    async def _scroll(self):
        AUp('move')
        await tween(0.4, lambda k: setattr(self, 'off', -140 * ease(k)))
        self.idx += 1
        self.off = 0
        if self.idx < 4:
            drain(1)
            self.lock = False
            return
        E.AU.stop_music(True)
        AUp('heart')
        await wait(1.6)
        AUp('heart')
        self.glitching = True
        G.fx['glitch'] = 0.35
        for i in range(max(0, G.state['battery'] - 20)):
            set_battery(G.state['battery'] - 1)
            if i % 2 == 0:
                AUp('drain')
            await wait(0.12)
        set_battery(20)
        await say(L('...Her.', '...Cô ấy.'))
        AUp('heart')
        G.fx['glitch'] = 0.6
        await say(L('A lotus bouquet. Of course it had to be lotus. A green ribbon, her colour. Christmas lights. Strawberries on the cake.', 'Một bó hoa sen. Tất nhiên phải là sen. Dải ruy băng xanh lá, màu cô ấy thích. Đèn Giáng sinh. Dâu tây trên bánh cưới.'))
        AUp('heart')
        await say(L("Everything only the two of us would understand. ...Or maybe I'm the only one who still remembers.", 'Toàn những thứ chỉ hai đứa mới hiểu. ...Hay chỉ còn mình là nhớ.'))
        G.fx['glitch'] = 0.9
        AUp('glitch')
        await wait(0.8)
        G.fx['glitch'] = 0
        self.glitching = False
        await fade_to(1, 0.3)
        self.end()

    def key(self, k):
        if k in ('down', 'ok', 'right'):
            self.scroll()

    def click(self, x, y):
        self.scroll()


async def chapter3():
    st = G.state
    G.hud['show'] = False
    G.fade['col'] = '#000'
    await title_card(L('Her Wedding', 'Đám cưới của cô ấy'), L('Chapter 3', 'Chương 3'))
    set_clock('10:47 PM')
    if st['battery'] < 24:
        set_battery(24)
    E.AU.music('night')
    room = dict(inBed=False, light=False, clockOff=True, laptopOpen=False)

    async def a_laptop(sc):
        room['laptopOpen'] = True
        AUp('click')
        await wait(0.6)
        sc.end()

    async def a_sleep(sc):
        await say(L('Not yet. Five minutes of scrolling first. Just five.', 'Chưa đâu. Lướt mạng năm phút đã. Chỉ năm phút thôi.'))

    async def a_window(sc):
        await say(L('The rain is softer now. The watch ticks in my pocket.', 'Mưa đã nhẹ hơn. Chiếc đồng hồ tích tắc trong túi.'))

    async def intro(sc):
        await fade_to(0, 1.2)
        G.hud['show'] = True
        await say(L('Home. Shoes off. Same four walls.', 'Về nhà. Cởi giày. Vẫn bốn bức tường đó.'))
    await explore(dict(
        width=W, floorY=150, startX=300, facing=-1,
        draw=lambda a, cam, sc: draw_room(a, 'night', room),
        drawFront=lambda a, cam, sc: room_light(a, 'night', room),
        hotspots=[H_(200, 108, 44, 20, L('Open the laptop', 'Mở laptop'), a_laptop, at=214, face=1),
                  H_(14, 118, 92, 22, L('Sleep', 'Đi ngủ'), a_sleep, at=60),
                  H_(128, 34, 60, 62, L('Window', 'Cửa sổ'), a_window, at=158)],
        init=lambda sc: sc.run(intro)))

    await fade_to(1, 0.5)
    await run_scene(LaptopFeed())
    await run_scene(ComposeMessage())

    def slump(a, cam, sc):
        draw_room(a, 'night', room)
        o = dict(LOOK['me'])
        o.update(facing=1, sit=True, eyesClosed=True)
        person(a, 222, 150, o)

    async def sleep_seq(sc):
        await fade_to(0, 1)
        await say(L('20%. The room keeps getting darker. Or is that me?', '20%. Căn phòng tối dần. Hay là mình?'))
        AUp('heart')
        await fx_to('dim', 0.5, 2)
        await say(L('Just... close my eyes. For a second.', 'Chỉ... nhắm mắt lại. Một giây thôi.'))
        AUp('heart')
        await wait(1.2)
        AUp('heart')
        await fx_to('dim', 0.92, 2.5)
        AUp('tick')
        await wait(0.6)
        AUp('tick')
        await wait(0.6)
        AUp('chime')
        await say(L('(Somewhere in my pocket, the watch begins to glow.)', '(Đâu đó trong túi áo, chiếc đồng hồ bắt đầu phát sáng.)'))
        sc.end()
    await explore(dict(width=W, floorY=150, startX=214, noWalk=True, draw=slump,
                       drawFront=lambda a, cam, sc: room_light(a, 'night', room),
                       hidePlayer=lambda sc: True, init=lambda sc: sc.run(sleep_seq)))
    await fade_to(1, 2, '#000')
    G.fx['dim'] = 0


# ======================= PART 4 — Fragments of 9/1 =======================
async def chapter4():
    st = G.state
    G.hud['show'] = False
    G.fade['col'] = '#000'
    await title_card(L('Fragments of 9/1', 'Mảnh vỡ của lớp 9/1'), L('Chapter 4', 'Chương 4'))
    set_clock('9/1')
    G.hud['frags'] = True
    G.hud['show'] = True
    E.AU.music('dream')
    while not all(st['frags'].values()):
        which = await hub()
        await fade_to(1, 0.6)
        await run_scene(FRAG_GAMES[which]())
        st['frags'][which] = True
        st['fragment_count'] = sum(1 for v in st['frags'].values() if v)
        save_game()
        AUp('chime')
        await fade_to(1, 0.6)
        E.AU.music('dream')
    G.hud['show'] = False
    if not st.get('photo_seen'):
        await run_scene(FinalPhoto())
        st['photo_seen'] = True
        save_game()
    await epilogue()
    await fade_to(1, 0.8)
    await hallway()
    await fade_to(1, 1.2, '#fff')


# ======================= PART 5 — The Choice =======================
async def chapter5():
    st = G.state
    G.hud['show'] = False
    G.hud['frags'] = False
    E.AU.music('dream')
    await title_card(L('The Choice', 'Lựa chọn'), L('Chapter 5', 'Chương 5'))
    G.fade['col'] = '#000'
    set_clock('9/1')
    v = dict(xa=0.0, mode='dream', her=None)

    def draw(a, cam, sc):
        a.blit(yard_base('vivid' if v['mode'] == 'vivid' else 'dream'), (0, 0))
        if v['xa'] > 0:
            g = cached('xyzglow', 60, 60, lambda s: soft_glow(s, 30, 30, 30, '#fff6d8', 0.7), alpha=True)
            g.set_alpha(int(255 * min(1, v['xa'])))
            a.blit(g, (202, 98))
            o = dict(LOOK['xyz'])
            o.update(facing=-1, alpha=v['xa'], frame=0)
            person(a, 232, 154, o)
        h = v['her']
        if h:
            o = dict(LOOK['her'])
            o.update(facing=h['f'], frame=h['fr'], alpha=h['a'], smile=True, blush=True)
            person(a, int(round(h['x'])), int(round(h['y'])), o)

    async def a_xyz(sc):
        await talk([('XYZ', L('You found them all. Every fragment.', 'Cậu đã tìm đủ rồi. Từng mảnh một.')),
                    ('XYZ', L('Here, the battery never runs out. Every day can be the last day of 9/1.', 'Ở đây, pin không bao giờ cạn. Ngày nào cũng có thể là ngày cuối cùng của lớp 9/1.'))])
        c = await choose([L('Stay in the past', 'Ở lại quá khứ'), L('Return to tomorrow', 'Trở về ngày mai')],
                         L('Do you want to stay here, where memories stay beautiful forever, or go back to reality and keep living?', 'Cậu muốn ở lại đây, nơi ký ức mãi đẹp, hay trở lại thực tại để sống tiếp?'), name='XYZ')
        sc.end('past' if c == 0 else 'reality')

    async def intro(sc):
        await fade_to(0, 1.5)
        await say(L('The schoolyard. The flame tree is blooming, like every June.', 'Sân trường. Cây phượng đang nở, như mọi tháng Sáu.'))
        AUp('chime')
        await tween(1.5, lambda k: v.__setitem__('xa', k))
        await say(L('...You.', '...Là ông.'))

    def look(sc):
        o = dict(LOOK['meWarm'])
        o['smile'] = bool(sc.v.get('smile'))
        return o
    choice = await explore(dict(
        width=W, floorY=156, startX=60, facing=1, draw=draw, look=look,
        hotspots=[H_(222, 118, 20, 38, L('Talk to XYZ', 'Nói chuyện với XYZ'), a_xyz, at=206, face=1, show=lambda sc: v['xa'] >= 1)],
        init=lambda sc: sc.run(intro)))
    st['choice'] = choice
    save_game()
    if choice == 'past':
        await ending_past(v)
    else:
        await ending_reality()


async def ending_past(v):
    G.hud['show'] = True
    await say(L('As you wish.', 'Như cậu muốn.'), name='XYZ')
    AUp('chime')
    await tween(1.2, lambda k: v.__setitem__('xa', 1 - k))
    v['mode'] = 'vivid'
    G.fx['flash'] = 1
    AUp('charge')
    set_battery(100)
    await fx_to('sat', 0.8, 1.5)
    v['her'] = dict(x=250, y=156, f=-1, fr=0, a=1.0)
    await say(L('Battery 100%. Everything is so bright.', 'Pin 100%. Mọi thứ rực rỡ quá.'))
    await say(L("And she's here. Smiling, like in the photo.", 'Và cô ấy ở đây. Mỉm cười, như trong tấm ảnh.'))
    if isinstance(G.scene, E.Explore):
        G.scene.v['smile'] = True
    await say(L('I open my mouth to finally say it...', 'Mình mở miệng, định cuối cùng cũng nói ra...'))
    h = v['her']
    h['f'] = 1
    E.AU.stop_music()

    def walk(k):
        h['x'] = 250 + k * 70
        h['y'] = 156 - k * 18
        h['a'] = 1 - k
        h['fr'] = int(k * 40) % 4
    blur = fx_to('blur', 1.6, 6)
    await tween(6, walk)
    await blur
    await fade_to(1, 2.5, '#000')
    G.fx['blur'] = 0
    G.fx['sat'] = 0
    G.hud['show'] = False
    await end_card(L('Beautiful… but never real.', 'Đẹp… nhưng không bao giờ là thật.'), L('Ending 1/3: Stay in the Past', 'Kết 1/3: Ở lại quá khứ'), 'past')


async def ending_reality():
    st = G.state
    one = bool(st.get('box_open'))  # opened her box: the "one and only" branch
    if one:
        await talk([('XYZ', L('Then wake up.', 'Vậy thì tỉnh dậy đi.')),
                    ('XYZ', L('Go wherever you like. Just remember the way home.', 'Đi đâu thì đi, nhớ đường về nghe cậu.')),  # same words as the old man in THE TICKET
                    ('XYZ', L('Keep her songs. Some things are not meant to stay in a dream.', 'Giữ lấy những bài hát ấy. Có những thứ không nên chỉ nằm lại trong mơ.'))])
    else:
        await talk([('XYZ', L('Then wake up.', 'Vậy thì tỉnh dậy đi.')),
                    ('XYZ', L('Go wherever you like. Just remember the way home.', 'Đi đâu thì đi, nhớ đường về nghe cậu.')),  # same words as the old man in THE TICKET
                    ('XYZ', L('The battery is low, but it charges, you know. A little, every time you stop for someone.', 'Pin thì yếu, nhưng nó sạc lại được đấy. Một chút, mỗi khi cậu dừng lại vì ai đó.'))])
    AUp('chime')
    await fade_to(1, 1.5, '#fff')
    E.AU.stop_music()
    st['day'] = 2
    set_battery(52)
    G.hud['shown'] = 52
    set_clock('7:00 AM')
    save_game()
    G.caption = dict(big='7:00 AM', small=L('Day 2', 'Ngày 2'), a=0.0)
    await tween(0.8, lambda k: G.caption.__setitem__('a', k))
    AUp('alarm')
    await wait(1.6)
    await tween(0.6, lambda k: G.caption.__setitem__('a', 1 - k))
    G.caption = None

    room = dict(inBed=True, light=True, clockOff=False, ringing=True, eyesOpen=True)

    async def a_up(sc):
        room['inBed'] = False
        room['ringing'] = False
        room['clockOff'] = True
        AUp('click')
        sc.px = 60
        await say(L('I slept until the alarm. When did that last happen?', 'Mình ngủ tới tận lúc chuông reo. Lần cuối như vậy là khi nào nhỉ?'))

    async def a_blinds(sc):
        room['sunbeam'] = True
        AUp('switch')
        E.AU.music('happy')
        await say(L('Huh. The sky picked a colour today.', 'Ơ. Hôm nay bầu trời đã chọn được màu rồi.'))

    async def a_work(sc):
        if not room.get('sunbeam'):
            room['sunbeam'] = True
            E.AU.music('happy')
        AUp('door')
        room['doorOpen'] = True
        sc.end()

    async def intro(sc):
        await fade_to(0, 1.5)
        G.hud['show'] = True
        await say(L('...Morning. The watch is gone. Battery 52%.', '...Sáng rồi. Chiếc đồng hồ đã biến mất. Pin 52%.'))
        if one:
            await say(L('But the little purple music player... is still in my pocket.', 'Nhưng chiếc máy nghe nhạc nhỏ màu tím... vẫn còn trong túi áo.'))
    up = lambda sc: not room['inBed']
    await explore(dict(
        width=W, floorY=150, startX=60,
        draw=lambda a, cam, sc: draw_room(a, 'sun', room),
        hidePlayer=lambda sc: room['inBed'], look=lambda sc: dict(smile=True),
        hotspots=[H_(26, 116, 78, 24, L('Get up', 'Thức dậy'), a_up, cost=1, noWalk=True, show=lambda sc: room['inBed']),
                  H_(128, 34, 60, 62, L('Open the blinds', 'Kéo rèm lên'), a_blinds, at=158, show=lambda sc: up(sc) and not room.get('sunbeam')),
                  H_(292, 90, 22, 60, L('Go to work', 'Đi làm'), a_work, cost=2, at=300, show=up)],
        init=lambda sc: sc.run(intro)))
    await fade_to(1, 0.8, '#000')

    set_clock('8:12 AM')
    peds = make_peds('warm', 7)
    nb = dict(x=0, state='none', hx=420, ht=0.0, f=-1, a=1.0, walk=False)

    def draw(a, cam, sc):
        draw_street(a, cam, 'warm')
        draw_peds(a, cam, peds)
        if nb['state'] != 'none':
            o = dict(LOOK['echo' if one else 'stranger'])
            o.update(facing=nb['f'], frame=int(nb['ht'] * 7) % 4 if nb['walk'] else 0, smile=True, alpha=nb['a'])
            person(a, int(round(nb['hx'] - cam)), 153, o)
        if nb['state'] == 'dropped':
            R(a, int(round(nb['x'] - cam)) - 4, 149, 9, 4, '#4a7ac8')
            (berry_icon if one else lotus_icon)(a, int(round(nb['x'] - cam)) - 2, 146)

    def upd(dt, sc):
        upd_peds(peds, dt)
        nb['ht'] += dt
        if nb['walk']:
            nb['hx'] += nb['f'] * 18 * dt

    STR = L('Stranger', 'Người lạ')

    async def a_pick_one(sc):
        nb['state'] = 'picked'
        nb['walk'] = False
        AUp('pick')
        await say(L("A notebook. There's a little strawberry sticker on the cover.", 'Một cuốn sổ. Trên bìa có dán hình một trái dâu tây nhỏ.'))
        side = -1 if nb['hx'] < sc.px else 1
        sc.facing = side
        await say(L('Excuse me! You dropped this!', 'Chị gì ơi! Chị làm rơi cái này!'), name=ME)
        nb['f'] = -side
        fr, to = nb['hx'], sc.px + side * 16
        await tween(1.2, lambda k: nb.__setitem__('hx', lerp(fr, to, k)))
        E.AU.stop_music()
        await say(L('(Glasses. A ponytail. A green scarf. ...For a second, my heart stops.)', '(Kính cận. Tóc buộc đuôi ngựa. Khăn quàng xanh lá. ...Trong một giây, tim mình như ngừng đập.)'))
        await talk([(STR, L("Oh! That's mine! Thank you so much!", 'Ôi! Của tôi đó! Cảm ơn anh nhiều lắm!')),
                    (ME, L('(She even laughs the way she did.)', '(Đến cả nụ cười cũng giống hệt cô ấy.)')),
                    (ME, L('...Nice sticker.', '...Hình dán đẹp đó.')),
                    (STR, L('Strawberry! My friends say it suits me. Have a good day!', 'Dâu tây đó! Bạn bè bảo hợp với tôi lắm. Chúc anh một ngày tốt lành!'))])
        E.AU.music('dream')
        await wait(0.4)
        nb['f'] = side
        nb['walk'] = True
        await tween(2.5, lambda k: nb.__setitem__('a', 1 - k))
        await say(L('(...Christina?)', '(...Christina?)'))
        await say(L('(No. Of course not. She is someone new. Someone kind. Someone I could even like.)', '(Không. Tất nhiên là không. Đó là một người mới. Một người tốt. Một người mình còn có thể quý mến.)'))
        sc.v['smile'] = True
        await say(L('(But in every new face, I will keep looking for her. I think I always will.)', '(Nhưng trong mỗi gương mặt mới, mình vẫn sẽ tìm cô ấy. Có lẽ mãi mãi là như vậy.)'))
        await wait(0.8)
        sc.end()

    async def a_pick(sc):
        if one:
            await a_pick_one(sc)
            return
        nb['state'] = 'picked'
        nb['walk'] = False
        AUp('pick')
        await say(L("A notebook. There's a lotus sticker on the cover.", 'Một cuốn sổ. Trên bìa có dán hình hoa sen.'))
        side = -1 if nb['hx'] < sc.px else 1
        sc.facing = side
        await say(L('Excuse me! You dropped this!', 'Chị gì ơi! Chị làm rơi cái này!'), name=ME)
        nb['f'] = -side
        fr, to = nb['hx'], sc.px + side * 16
        await tween(1.2, lambda k: nb.__setitem__('hx', lerp(fr, to, k)))
        await talk([(STR, L("Oh! That's mine! Thank you so much!", 'Ôi! Của tôi đó! Cảm ơn anh nhiều lắm!')),
                    (ME, L('Nice sticker.', 'Hình dán đẹp đó.')),
                    (STR, L('A lotus. My grandpa sells them by the bridge. Have a good day!', 'Hoa sen đó. Ông tôi bán hoa sen gần cây cầu. Chúc anh một ngày tốt lành!'))])
        sc.v['smile'] = True
        await wait(0.4)
        nb['f'] = side
        nb['walk'] = True
        await tween(2, lambda k: nb.__setitem__('a', 1 - k))
        await say(L('...You too.', '...Chị cũng vậy nhé.'))
        await wait(0.8)
        sc.end()

    async def z_sun(sc):
        await say(L('Same street. ...It looks different in the sun.', 'Vẫn con phố đó. ...Dưới nắng trông nó khác hẳn.'))

    async def z_meet(sc):
        nb['state'] = 'walk'
        nb['hx'] = sc.px + 150
        nb['f'] = -1
        nb['walk'] = True
        await wait(3.2)
        nb['x'] = int(round(nb['hx']))
        nb['state'] = 'dropped'
        AUp('thud')
        await wait(0.6)
        await say(L("She dropped something. She hasn't noticed.", 'Cô ấy làm rơi gì đó. Hình như không để ý.'))

    async def intro2(sc):
        await fade_to(0, 1)
    await explore(dict(
        width=640, floorY=153, startX=16, maxX=612, draw=draw, update=upd,
        look=lambda sc: dict(smile=bool(sc.v.get('smile'))),
        hotspots=[H_(lambda: nb['x'] - 6, 140, 12, 14, L('Pick it up', 'Nhặt lên'), a_pick, at=lambda: nb['x'], show=lambda sc: nb['state'] == 'dropped')],
        zones=[dict(x=40, act=z_sun), dict(x=200, act=z_meet)],
        init=lambda sc: sc.run(intro2)))
    await wait(0.3)
    await fade_to(1, 2.5, '#000')
    G.hud['show'] = False
    if one:
        await end_card(L('A new day. A new face. But my whole heart still belongs to her.', 'Một ngày mới. Một gương mặt mới. Nhưng cả trái tim mình vẫn thuộc về cô ấy.'),
                       L('Ending 3/3: THE ONE AND ONLY', 'Kết 3/3: THE ONE AND ONLY'), 'one')
    else:
        await end_card(L('Another usual day, but this time, he smiled.', 'Lại một ngày bình thường, nhưng lần này, anh đã mỉm cười.'), L('Ending 2/3: Return to Reality', 'Kết 2/3: Trở về thực tại'), 'reality')


async def end_card(line, label, key):
    if key not in G.endings:
        G.endings.append(key)
    save_settings()
    G.caption = dict(big=line, small=None, a=0.0)
    await tween(2, lambda k: G.caption.__setitem__('a', k))
    await wait(3)
    G.caption['small'] = label
    await wait(2.5)
    await tween(1.2, lambda k: G.caption.__setitem__('a', 1 - k))
    G.caption = None
    E.AU.stop_music()


CHAPTERS = [chapter1, chapter2, chapter3, chapter4, chapter5]
