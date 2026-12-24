"""새 주인공의 도트 원본. 글자 하나가 도트 한 칸이다.

k 외곽선 · h H l 머리(어둠·밝음) · s S b 살갗(그늘·볼) · t T D 옷(그늘·진함) · w g G 신발과 걸레 · r 입 · c 눈물
INFO: 방향, 발 가운데 x, 발바닥 y, 턱 y, 허리 y, 몸 가운데 x, 걸레 받침 x 범위, 소매 상자들, 머리가 있는 줄별 x 범위, 똥머리(이 줄까지 / 줄별로 이 칸 왼쪽)
"""
INFO = {
    'idle': ('front', 11, 38, 22, 31, 11, (17, 99), [(0, 24, 6, 31), (16, 24, 19, 28)], {'*': (3, 18)}, 8),
    'down1': ('front', 14, 40, 22, 32, 14, (17, 99), [(0, 24, 8, 30), (18, 24, 24, 30)], {'*': (5, 22), 21: (7, 20), 22: (9, 18)}, 7),
    'down2': ('front', 18, 40, 22, 32, 17, (0, 12), [(0, 24, 11, 30), (22, 24, 30, 31)], {'*': (9, 26), 21: (11, 22), 22: (12, 21)}, 7),
    'up1': ('back', 13, 38, 20, 31, 13, (19, 99), [(0, 23, 7, 31), (18, 24, 22, 31)], {'*': (4, 22)}, 8),
    'up2': ('back', 13, 38, 20, 31, 13, (19, 99), [(0, 23, 7, 31), (18, 24, 22, 31)], {'*': (4, 22)}, 8),
    'up0': ('back', 13, 38, 20, 31, 13, (19, 99), [(0, 23, 7, 31), (18, 24, 22, 31)], {'*': (4, 22)}, 8),
    'side0': ('side', 13, 39, 21, 31, 0, (21, 99), [(15, 25, 27, 28)], {'*': (4, 23)}, {8: 12, 9: 10, 10: 9}),
    'side1': ('side', 12, 39, 21, 31, 0, (24, 99), [(15, 25, 27, 30)], {'*': (4, 23)}, {8: 11, 9: 9, 10: 9}),
    'side2': ('side', 13, 39, 21, 31, 0, (25, 99), [(15, 25, 27, 30)], {'*': (4, 24)}, {8: 11, 9: 9, 10: 9}),
    'stand': ('front', 13, 38, 22, 31, 13, None, [(0, 24, 8, 31), (19, 24, 28, 31)], {'*': (5, 24)}, 8),
    'joy0': ('front', 18, 39, 23, 32, 18, None, [(0, 18, 13, 28), (24, 18, 35, 28)], {'*': (11, 26), 21: (12, 25), 22: (13, 24), 23: (14, 23)}, 9),
    'joy1': ('front', 18, 41, 23, 32, 18, None, [(0, 18, 13, 28), (24, 18, 35, 28)], {'*': (11, 26), 21: (12, 25), 22: (13, 24), 23: (14, 23)}, 9),
    'oops': ('front', 16, 38, 22, 31, 16, None, [(0, 19, 11, 26), (22, 19, 32, 26)], {'*': (8, 24), 18: (9, 23), 19: (9, 23), 20: (9, 23), 21: (10, 22), 22: (11, 21)}, 8),
    'cry': ('front', 13, 38, 22, 31, 12, None, [(0, 22, 8, 27), (18, 24, 25, 31)], {'*': (4, 22), 22: (9, 17)}, 8),
    'think': ('q34', 18, 38, 20, 30, 18, (24, 99), [(0, 22, 17, 27), (24, 22, 30, 27)], {'*': (4, 25)}, {5: 99, 6: 14, 7: 12, 8: 12, 9: 10, 10: 9, 11: 8}),
    'yawn': ('q34', 16, 40, 22, 32, 16, (23, 99), [(0, 24, 14, 28), (22, 24, 29, 28)], {'*': (3, 24)}, {7: 99, 8: 12, 9: 11, 10: 9, 11: 8}),
    'doze': ('q34', 13, 39, 23, 31, 12, (18, 99), [(0, 24, 8, 33), (16, 24, 21, 30)], {'*': (5, 23), 22: (8, 20), 23: (10, 19)}, {8: 99, 9: 10, 10: 8}),
    'proud': ('q34', 17, 39, 22, 31, 18, None, [(0, 24, 12, 31), (22, 24, 27, 31)], {'*': (5, 26)}, {7: 99, 8: 13, 9: 12, 10: 10}),
    'reach': ('crouch', 14, 38, 23, 30, 0, None, [(12, 26, 27, 31)], {'*': (4, 26)}, {8: 99, 9: 12, 10: 9, 11: 8}),
    'pet': ('crouch', 14, 37, 22, 29, 0, None, [(12, 24, 29, 30)], {'*': (4, 26), 22: (8, 23)}, {7: 99, 8: 12, 9: 9, 10: 8}),
}
DOTS = {
    'idle': """\




.........kkkk
.........khhhk
........khHHHhk
........kHtttHk
........kHHHHkk
.......khhhhhhhkk
.....kkhhhhhhhhhk
....khllhhhhhhhhhk
...kHllhhhhhhhHhlhk
...khhhhhHhhhHHhhhhk
...khhhhHhhhHSSHhhhk
...khhHHSHHHsssSHhhk
...khHhsssssssssSHHk
...kHHsskssssskssHHk
...ksHsskssssskssHsk
...ksHsskssssskssHskkTk
....kHSsssssssssSHk.ktk
.....kSsssSSSsssSk..ktk
......khssssssslk...kgk
......kHHHHHHHHkk...kgk
.....ktttTTTTTttTk..kkk
....kttttttTttttttkksssk
....kttttttTttttTttkSSsk
...kttkttttTttttkttkSSsk
...kttkttttTttttkkkkkkk
...kttkttttTttttk...kgk
...kDTkttttTttttk...kgk
...ksskTTTTTTTTDk...kgk
....kkktttttttttk...kgk
......ktttkkktttk...kgk
......ktttk.ktttk..kDTDk
......kTTTk.kttTk.kktTtkk
.....ktwtTk.kTtwwkwwwgwwwk
.....kwwwtk.ktwwwkwgwwwgwk
.....kkkkk...kkkkkkkkkkkkk
""",
    'down1': """\



............kkk
...........khhhk
..........khhhhhk
..........kHHHHHk
..........kkHHHkk
.........khhhhhhhkk
........khhhhhhhhhhk
.......khhhhhhhhhhhk
......khhhhhhhhhhhhhk
.....khhhhhHhlhhhhhlhk
.....khhhhHHhhhHHHhhhk
.....khhhHSHhhHhsHhhhk
.....khHHhsHHHlSsSHhhk
.....kHHsssssssssssHHk
.....khHsskssssskssHHHk
.....ksHsskssssskssHHHk
.....ksHssksssssksSHHkk
......kHSSsssssssSsHkk
....kk.kHsssSkksssSk
....kTkkkHssssssskk
....kGTTkkkHHHHHkk
.....ktHkktTTTTTTtk
......kssskttTtttttk
.....ktksskttTttttttk
.....ktkssGGtTTTttttk
.....ktttkkgGtgkTtttk
.....kttDDTGgkkkttttk
......kkkTttksssTttk
........kTtTDssskkk
........ktTDTkkkGkk
........kttttTTkgkk
........kttttkTTkgGk
........kttttkTTTkGGk
........kttttkDDDkkTTk
........kTTTtkTTkkkTTTkkkkk
.......kgwwttkTtGwwwwwwwwwwk
.......kwwwwtkkkwwwggwgwgwwk
........kkkkk...kkkkkkkkkkk
""",
    'down2': """\



...............kkkk
..............khhhhk
..............khhhhhk
..............kHHHHHk
..............kkHHHHk
............kkhhhhHhhk
............khhhhhhhhhk
...........khhhhhhhhhhhk
..........khhhhhhhhhhhhhk
.........khhhhhhllhHhhhhk
.........khhhHHhhhhHHhhhhk
.........khhhHSHhhhhSHHhhk
.........khhHSsHHHSsshHhhk
.........kHHsssssssssssHHk
.........kHHsskssssskssHhk
.........kHHsskssssskssHSk
.........khHsssssssssssHsk
..........kHSSssssssSSskk
...........kSssskkbssskk.kk
............khsssssssk..ktk
............kHHHHHHHHkkkTtk
...........kTtTTTTTTTkkktk
...........ktttttTttTsssk
..........kttttttTttkssktk
..........ktttkTTTtkGssktk
..........kttttkTtkgGktttk
...........ktttTkkgGDDkTTk
...........kttTsssktttkkk
............kkksssDTttk
............kkkkkkTTTTk
............kkgkTTttttk
...........kGwkTtkttttk
..........kkgkTtTkttttk
.........kTTkkDDkkttttk
....kkkkkTTTkkkTTktTTTk
...kgwwwwwwwwwwGTkktwwwk
...kgwgwwwggwwwkkktwwwwk
....kkkkkkkkkkk...kkkkk
""",
    'up1': """\




...........kkkkk
..........khhhhhk
.........kHhhhhhk
.........kHhhhhhk
.........kHHHHHHHk
.......kkktHHHHktHkk
......khhhHTttTtHhhhk
......khhhhHHkHHhhhhk
.....khhhhhhhhhhhhhhhk
.....khhhhhhhhhhhhhhhk
.....khllhhhhhhhhllhhk
....kShhhhlhhhhlhhhhhhk
....ksHhhhhhhhhhhhhhHsk
....ksHHhhhhhhhhhhhHHsk
....kSHHhhhhhhhhhhHHHSk
.....kkHHHhhhhhhhHHHkk
.......kHHHHHHHHHHHk
........kkkHHHHkkkk..kk
........kDTtttTTTkk..kTk
.......ktttttttttttk.kgk
......ktttttttttttttkkgk
.....ktttttTTtTTtttttkGsk
.....kttTttTTTTTttTtttksk
....ktttktttTTTtttkTttksk
....kttTkttttTttttkktTTk
....kTDDDtttttttttk.kkkgk
....ksskDtttttttttk...kgk
.....kk.kDDTTTDTTTk...kgk
........ktttttTtttk...kgk
........kttttkTtttk...kTDk
........kTkktkTtttkkkkTttkkkk
........kDttkkTtttkggwwwwwwwwk
........kTTTTkDDDDkggggwgwwgwk
........kTTTTkTTTtkkkkkkkkkkk
........kTkkk.kkkkk
""",
    'up2': """\




...........kkkkk
..........khhhhhk
.........khhhlhhHk
.........khhhhhhHk
.........kHHHHHHHk
.......kkHtHHHHHtkkk
......khhhHtttttHhhhk
.....khhhhhHHHHHhhhhhk
.....khhhhhhhhhhhhhhhk
.....khhhhhhhhhhhhhhhk
.....khllhhhhhhhhhlhhk
....kShhhhllhhhllhhhhHk
....ksHhhhhhhhhhhhhhHsk
....ksHHhhhhhhhhhhhHHsk
....kSHHHhhhhhhhhhHHHsk
.....kkHHHHhhhhhHHHHkk
.......kHHHHHHHHHHHk
........kkkkHHHkkkk..kTk
........kHtttttTDkk..kTk
.......ktttttttttttk.kgk
......ktttttttttttttkGgk
.....ktttttTTtTTtttttkkbk
.....kttTttTTTTTttTtttkSk
....ktttTtttTTTtttDtttkSk
....kTTTTttttTttttkkTTTk
....kTTDTtttttttttk.kkkgk
....ksSkttttttttttk...kgk
.....kk.kTTDDDDTTTk...kgk
........ktTTTTTtttk...kgk
........kTTTTkttttk...kTTk
........ktTtTkDkktkkkkkTTkkkk
........kkTTTkkttkkgwwwwwwwwwk
........kTTTTkTTTTkgggwwggwgwk
........kTTTTkTTTTkkkkkkkkkkk
.........kkkk.kDDTk
...............kkk
""",
    'up0': """\




...........kkkkk
..........khhhhhk
.........kHhhhhhk
.........kHhhhhhk
.........kHHHHHHHk
.......kkktHHHHktHkk
......khhhHTttTtHhhhk
......khhhhHHkHHhhhhk
.....khhhhhhhhhhhhhhhk
.....khhhhhhhhhhhhhhhk
.....khllhhhhhhhhllhhk
....kShhhhlhhhhlhhhhhhk
....ksHhhhhhhhhhhhhhHsk
....ksHHhhhhhhhhhhhHHsk
....kSHHhhhhhhhhhhHHHSk
.....kkHHHhhhhhhhHHHkk
.......kHHHHHHHHHHHk
........kkkHHHHkkkk..kk
........kDTtttTTTkk..kTk
.......ktttttttttttk.kgk
......ktttttttttttttkkgk
.....ktttttTTtTTtttttkGsk
.....kttTttTTTTTttTtttksk
....ktttktttTTTtttkTttksk
....kttTkttttTttttkktTTk
....kTDDDtttttttttk.kkkgk
....ksskDtttttttttk...kgk
.....kk.kDDTTTDTTTk...kgk
........kttttkttttk...kgk
........kttttkttttk...kTTk
........kttttkttttkkkkTttkkkk
........ktttTkTtttkggwwwwwwwwk
........kwwwTkTwwwkgggwwgwwgwk
........kwwwwkwwwwkkkkkkkkkkk
.........kkkk.kkkk
""",
    'side0': """\




.......kkkkk
......khhhhHk
.....khhhhHHk
.....khhhHDtkkkkkkk
....khhHHTTHhhhhhhhkk
....khhHkTHhhhhhhhhhhkk
.....kkHkHhhhhhhhhhhhhhk
.......kHhhlllhhhllhHhhHk
.......kHhhhhhhhhhhHHHhhk
.......kHhhhhhhhhhhHSHHhk
.......kHHhhhhhhHhHSSsHHk
.......kHHHhhHhhHHSsssHk
.......kHHHHHHHHssssksk
.......kHHHHhSHHssssksk
........kHHHSSHHssssksk
........kkHHHShHsSSsssk.kDk
..........kHHHhHsSSsssk.kTk
..........kkkHHhsssssk..kTk
............ktTkkHkkk...kgk
............ktttTTDk....kgk
...........ktttttkDkkk.kkGk
...........ktttttttTkkkksssk
...........ktttTtttttttTSssk
..........kttttTkttttttDSssk
..........kttttttkkkkkkkkgk
..........ktttttttkk....kgGk
..........kttttttttk.....kgk
..........kTTTTTTTDk.....kgk
..........kttttttTTk.....kgk
..........ktttttkTTTk....kgk
.........ktttttkTTTTk....ktk
........kTTtttkkTTTTk....kTk
........kttTtk..kTTTk.kkkkTkkkkk
........kgwwk...kTTttkwwwwwwwwwwk
.........kwww...kttwwkwwwwwwwwwwk
..........kkk....kkkkkkkkkkkkkkk
""",
    'side1': """\




.......kkHkk
......khhhhHk
.....khhhhHDk
.....khhHHTtkkkkkkk
....khhHHTTHhhhhhhhkk
....khHHHHHhhhhhhhhhhk
.....kkkkHhhhhhhhhhhhhk
.......kHhhlllhhhlhhHhhk
.......kHhhhhhhhhhhHHhhk
.......kHhhhhhhHhhhHsHhk
.......kHHhhhhhHhhHSsSHk
.......kHHHhhHhHHHssssHk
.......kHHHHHHhhssskssk
.......kHHHHsSHhssskssk
........kHHHsShhssskssk
........kHHHHlhhsSSsssk
.........kHHHHhhssSsssk
..........kkkHHHsssssk
............kTkHkkkkk
...........kttttGk
..........ktttttkGkkk
..........kttttttGgkSk
..........kttDtttGkkksk
..........kttTktttttkkkk
..........ktttTDttttDsssk
..........ktttttkkkkksssk
..........kttttttttk.kkGkk
..........kTDDTTTTDk..kkwgk
..........ktttttTTTk....kgk
.........ktttttTTTTk.....kgk
........kTttttkkTTTTk.....kgk
........kTttttk.kTTTk......kTkk
.......kttttTk..kDTTkk...kkkTtTkkkk
.......ktwwtk....kTtwwk.kwwwwwwwwwwk
........kgwwk....kttwwk.kwwgwwwwwgwg
.........kkkk.....kkkk...kkkkkkkkkkk
""",
    'side2': """\



........kkk
.......khhhk
......khhhhHk
......khhhHHHk
.....khhhHTtHHkkkkkk
.....khhHHTHHhhhhhhhkk
.....kHHHHHhhhhhhhhhhhk
......kkkHhhlhhhhhhhhhhk
........khhhlllhhhlhHhhhk
.......kHhhhhhhhhhhhHHhhk
.......kHHhhhhhhHhhHSSHhk
.......kHHHhhhhhHhhHSSHHk
.......kHHHHhHHhHHlsssSHk
.......kHHHHHHHHssssksSk
.......kHHHHHshHssssksSk
........kHHHHshHssssksSk
.........kHHHhhHssSSsssk
..........kHHHHhsssssssk
...........kkHHHsssssSk
............kTTkkHkkkk
............ktttTGkk
...........kttttTGGGkk
...........ktttttGGgksk
...........ktttttttkkkSk
..........ktttktttttttkk
..........kttttTTttttkssk
..........ktttttTkkkkkssk
..........kTttttttTk..kkkk
..........kTTTTTTTTk...kkgk
..........ktttttTTTk.....kgk
..........ktttttTTTTk.....kgk
.........kttttkkTTTTk......kGk
........kTttttk.kTTTk......kDTk
.......ktwTTtk..kTTTkk....kkkTtkkkkk
.......ktwwgk...kTTtwwk..kwwwwwwwwwwk
........kgwwk...kTttwwk..kwgwwgwwwwww
.........kkk.....kkkkk...kkkkkkkkkkkk
""",
    'stand': """\




............kkkk
...........khhhhk
...........khHHHHk
...........kHtttHk
...........kkkkkkk
.........kkhhhhhhHk
........khhhhhhhhhhk
.......khlhhhhhhhhhlk
......kHhhhhhhhhHhhhhk
......khhhhHhhhHlHhhhk
......khhhHhhhhHssHhhk
......khhHllHHHsssSHhk
......kHssssssssssshHk
......kHHskssssskssSHk
......kSHskssssskssSHSk
......kSHskssssskssSHSk
.......kHbsssssssbSSkk
........kSsssrrssssHk
.........ksssssssskk
.........kHHHHHHHHkk
........ktttTTTTTttDk
.......kttttttTtttttTk
......ktttTtttTtttDttTk
....kktttkttttTtttDtttkk
...kSsTtkkTtttTtttkkttbsk
...ksssk.kTtttTtttDkkbssk
....kkbk.kTtttTtttk.kSkk
.........kTTTTTTTTk
.........kttttttttk
.........DtttkkTttTk
.........kttDk.kttTk
........kkttDk.kttDk
.......kgwtTk..kTtwwk
.......kwwgtk..ktwwwk
.......kkkkkk...kkkkk
""",
    'joy0': """\




.....kkkkkkkk
....kwwwwwwwwk...kkkk
....kwgwwgwgwk..khhhhk
....kggggggggk.kHHHHhHk
.....kkkTTkkk..kHtttHHk
.......kTTk....kHHHHkk
.......kgk...kkhhhhhhhkk
.......kgk...khhhhhhhhhhk
.......kgk..kllhhhhhhhhhhk
.......kgk.khlhhhhhhhHhhlhk
.......kgk.khhhhHhhhHhHhhhk
.......kgk.khhhHhhhHlshHhhk
.......kgk.khHHSHHHhsssHHhk
.......kkk.kHHssssssssssHHk.kk
......kssskHHsskksssskkshHkkssk
......kssSksHsksskssksskHHsksssk
......kssSHHHSbssssssssbhHHksssk
......kkkktTHHsssrrrrsssHkDtTkkk
......kgktttTHssssDDssssHttttkk
......kgkkttttksssssssskttttk
......kgk.kttttkkkkkkkkttttk
......kgk..kttttTTTTTTttttk
......kgk...ktttttTtTttttk
.............kTtttTtttttk
.............kTtttTttttk
.............kTtttTttttk
.............kTtttTttttk
.............kTtttTttttk
.............kDTTTTTTTTk
.............kDttttttttk
.............kttttkktttTk
.............ktttk..kttTk
.............kTttk..kttTk
............kgwtTk..kTtwgk
............kwwwtk..ktwwwk
............kkkkk....kkkkk
""",
    'joy1': """\




.....kkkkkkkk
....kwwwwwwwwk...kkkk
....kwgwwgwgwk..khhhhk
....kggggggggk.kHHHHhHk
.....kkkTTkkk..kHtttHHk
.......kTTk....kHHHHkk
.......kgk...kkhhhhhhhkk
.......kgk...khhhhhhhhhhk
.......kgk..kllhhhhhhhhhhk
.......kgk.khlhhhhhhhHhhlhk
.......kgk.khhhhHhhhHhHhhhk
.......kgk.khhhHhhhHlshHhhk
.......kgk.khHHSHHHhsssHHhk
.......kkk.kHHssssssssssHHk.kk
......kssskHHsskksssskkshHkkssk
......kssSksHsksskssksskHHsksssk
......kssSHHHSbssssssssbhHHksssk
......kkkktTHHsssrrrrsssHkDtTkkk
......kgktttTHssssDDssssHttttkk
......kgkkttttksssssssskttttk
......kgk.kttttkkkkkkkkttttk
......kgk..kttttTTTTTTttttk
......kgk...ktttttTtTttttk
.............kTtttTtttttk
.............kTtttTttttk
.............kTtttTttttk
.............kTtttTttttk
.............kTtttTttttk
.............kDTTTTTTTTk
............kttttkkkttttk
..........kkttttk...kttttkk
..........kwtTtk.....ktTTwkk
..........ktwtTk.....kDTwtTk
...........kttk.......kttTk
............kk.........kkk
""",
    'oops': """\




...............kkkk
..............khhhhkkhk
.............kHHHHhhhHk
.............kHtttHHHk
.............kkHHHHkk
...........kkhhhhhhhk
..........khhhhhhhhhhk
..........kllhhhhhhhhhk
.........khlhhhhhhhHhhlk
........khhhhhHhhhHSHhhhk
........khhhhHhhhHSsHhhhk
........khhHHSHHHSsssHhHk
........kHHhsssssssssSHHk
........kHHSskssssskssHkk
.....kkkksHSskssssskssHSkkkk
....kssSksHSsssssssssSHSksSsk
....kssskHHSbssrrrssSSHkkSssk
....kssTttkSsssrDrsssbkttrSsk
.....kkttttkbssbbbssbkttttkk
......kDttttkkkkkkkkkttttTk
.......kDtttttTTTTTTttttTk
........kkttttTTTtTttttTk
..........kTttttTttttTTk
...........kttttTttttkk
...........kttttTttttk
...........kttttTttttk
...........kttttTttttk
...........kTTTTTTTTTk
...........ktttttttttTk
..........kttttkkkTtttk
........kkttttk...kttttkk
........kwtTtk.....ktTTwkk
........ktwtTk.....kDTwtTk
.........kttk.......kttTk
..........kk.........kkk
""",
    'cry': """\




............kkkk
...........khhhhk
..........khHHHhhk
..........kHtttHhH
.........kkHHHHHHk
........khhhhhhhHk
.......khhhhhhhhhhk
......khlhhhhhhhhhhk
.....khlhhhhhhhHhhlHk
.....khhhhHhhhHhHhhhk
.....khhhHHhhHHsHHhhk
.....khhHShHHHsSsHHhk
.....kHHShHsssskksHHk
....kHHSssssssssssSHHk
....ksHSsHHssskkksSHSk
....ksHkkHsssssSksSHSk
.....kksssksssswcsSkk
.....kbsssksrhsscsk
....kTtbbHSssssskk
....ktttkkkHHHkkkk
....kttkttTTTTTtttk
....ktttttttTttttttk
.....kTTktttTttttktk
......kkktttTttttkttk
........ktttTttttkttk
........ktttTttttkttk
........ktttTttttkTTk
........kTTTTTTTTkssk
........kttttttttkkk
........ktttkktttk
........ktttkktttk
........kTTTkkTTTk
.......ktwtTkkTtwtk
.......kwwwTkktwwwk
.......kkkkk..kkkkk
""",
    'think': """\




.......kkk
.......khhkk..kkkkk
......khhhHDkkHhhhhkkk
.....khhhHTHHhhhhhhhhhk
.....khhHTHHhhhhhhhhhhhkk
....kHhHHtHhhhhhhlhHHHhhhk
....kHHHHHhhhhhhhhhHsHHhhk
.....kkkkHhlhhhHhhhhsshHhk
........kHhhhhhHHhHsSsSHHk
........kHhhhhHSHHssskSsk
........kHhhhHHSSsssskssk
........kHHHhHsskssssksssk
........kHHHHHssksssssssSk
........kHHHHHsskSsssssSsk...kTk
.........kHsHHssssssksssk....kTk
..........ksHHHbsssSsssHk....ktk
...........kkHHSSksSsSSk.....kgk
.............kkkkskksSkk.....kgk
.............ktTHsssSHttkk...kgk
.............kttHSssSTttttkk.kkk
............kttkttkkkttTtttTksssk
............kttttttktTtkttttkSssk
............ktttttkTTTtkktttkSSkk
.............kttTkTtTttk.kkkkkkk
.............kkkDttttttk.....kgk
.............ktttttttttk.....kgk
.............kTTTTTTTTTk.....kgk
.............ktttttttttk.....kgk
.............ktttttktttk.....kgk
.............kttttkktttk.....ktk
.............kttttkktttk....kDDTk
.............ktTTTkkTTTk..kkktttkkk
............kwwwtk.kTtwwkkgwwwwwwwwk
............kwwwwk.ktgwwkkgwgwwwggwk
............kkkkkk.kkkkkk.kkkkkkkkk
""",
    'yawn': """\




.......kkk
......khhhkk
.....khhhHHk
.....khhHHttkkkkkkk
...kkhhHHTkHHhhhhhhkk
...kHhhHtkHhhhhhhhhhhk
....kkkHHHhhhhhhhhHhhhk
.......kHhhlhhhhllHHHhhk
.......khhhhhhHhhhHSHhhHk
......kHhhhhhHhhhhSSSHhHk
......kHHhhhHhlHHSsSShHHk
......kHHHhHhsssssssssHHk
......kHHHhHssskssskSsHk
......kHHHHHskksssssksHk
......kksSHHssssrrrsssHk...kk
.......kslHHssssrrrrssHk..kTk
........kHHhsssHrTTrssHk..kTk
.........kHHssksrDDkssk...kTk
..........kHHHssskrsSk....kgk
...........ktkssskSkkk....kgk
..........kttkssSkDTttt...kgk
.........kttkttkkTtttttkkksssk
.........kttttttTttttDtttTSssk
.........ktttttkttTttktttTSssk
.........kttttktttTTtkkttTtSsk
..........kkDDtttTtttk.kkkkGk
...........kTTtttttttk....kgk
...........ktttttttttk....kgk
...........kTTTTTTTTTk....kgk
...........ktttttttttk....kgk
...........kttttkktttk....kgk
...........ktttk.ktttk....kTk
...........ktttk.ktttk...kDTTk
...........ktttk.kTTDk..kktttGkk
..........kwwtTk.kTtwwkkwwwgwwwwk
..........kwwwTk.ktwwwkkwgwwwggwk
..........kkkkk..kkkkk..kkkkkkkk
""",
    'doze': """\




.......kkhkk
......kHhhhhk
......khhHHHk
.....khhhHHttk
.....khhHHtHHHkkkk
.....kkHHHHhhhhhhhkk
.......kHhhhhhhhhhhHk
.......khhhhhhhhhhhhhk
......kHhhhhhhhhhhhhhhk
.....kHhhhhhhhhhllhhhhk
.....kHHhhhhhHHhhhhHhlk
.....kHHHhhhHSHhhHHlhhhk
.....kHHHhHHsHHHHhSSHhhk
.....kHsHHSSssSSSssSHhhk
......ksHHsssssssssSHHHk
......kSHHskkkssssssHHk
.......kHhssssssskkkHk
.......kHhsssssssSksk
......kTHHSSssssssssk
.....ktttDHbSsssssskk
.....kttttTkkkkkkkk
....ktttttTTTTTkkgk
....ktTtttTtTTTTkggk
...kttktttttTttTkgkk
...kttktttttTtTktkssk
...kttktttttTtDktkssk
...kttktttttTtDkkkkSk
...kTTkDDTTTTTk...kGk
....ktDssSttTTDk...kwk
....kTTssbttTttk....kgk
....kttkkDkDtttk....kGkk
....ktttttkktttk.....kTDk
....kTtttk.kTTTk...kkkTTkkkkk
....kTtttk.kTTwwk.kwwwwwwwwwwk
....kTtwwwkkttwwGkkwwgwgwwwwwk
.....kkkkkk.kkkkk..kkkkkkkkkk
""",
    'proud': """\




........kkkk
.......khhhhk
......khhhhHHk
......khhHHHtkkkkkkkk
.....kHhHHtTkHhhhhhhHk
.....kHHHHDkHhhhhhhhhhk
......kkHkHhhhhhhhhhhhhkk
........kHhhlhhhhhlhHHhlk
........khhhhhhHhhhHSHHhhk
.......kHhhhhhhhhhhHsSHhhk
.......kHHhhhhhSHHSssSSHhk
.......kHHHhHSsssssssssHHk
.......kHHHHhskkksskkssSHk
.......kHhHHskssksksskkSk
.......kHsHHhssssssssssSk
........ksHHhSbsrssrssSSk
.........kkHhssssrrssssSk
...........khSsssssssssk
...........kHHSssssssHk
...........ktHHHHHHHHHk
..........kttttTTTTTTttk
.........kttttttttTtttttk
........ktttttttttTtttDttk
........kttTktttttTtttkttk
........ktttkTttttTtttkttk
........ktttkkttttTtttkTtk
.........ktkskttttTtttksk
..........ksskTTTTTTTTkk
...........kkTTTTTTTTTk
............ktttttttttk
............ktttTkktttk
............ktttk.ktttk
...........kktttk.kttTk
..........kgwwtk..kTtwwk
..........kwwwtk..ktwwwk
..........kkkkkk..kkkkkk
""",
    'reach': """\




........kkkk
.......khhhHk
......khhhhhHk
......khhHHTtk
....kkhhHHttkkkkkkkk
....kHhHHTtHHhhhhhhhkk
.....kHHHHHhhhhhhhhhhhkk
......kkHHhhhhhhhhhhhhhk
........khhllhhhhllhHhlhk
.......kHhhhhhhHhhhhHHhhkk
.......kHhhhhhHHhhhHSHHhhk
.......kHHhhhHHSHhHSSSHHhk
.......kHHHhHhsHHHSsSlSHhk
.......kHHHHHssssssssssHHk
.......kHsHHsssksssskssHk
.......kHsHHsssksssskksk
........ksHHsssksssskSsk
.........kkHSSsssssssSsk
...........kSSsskSSssshk
..........kHHSsssSSssSk
.........ktttHHHHHHHkk
.........kttttTTTTDtk
........ktttTttTTttttk
.......kDttDtttttttttGk
.......kDttkTkkkttkttttkkk
......ktDtttttssbkkktttbsHk
......kTTktttTssskkkTTTsssk
......kttTkkkkkkkkttkkksSSk
......ktTtttttttktttk..kkk
......ktTttDttttktttk
.......kTTktttttkTTTk
........kkktttTkTTTk
.........kTDTTkkDDDk
.........kTwwwtDTTTT
.........kkkkkkkkkkk
""",
    'pet': """\



.......kkkkk
.......khhhk
......khhhhHk
......khhhHHk
....kkHhHHTTHkkkkkkk
....khhHHtHHHhhhhhhhkk
.....kHHHHHhhhhhhhhhhhk
......kkHHhhhhhhhhhhhhhk
........khhhlhhhhhlhhhlhk
.......kHhhhhhhHhhhHHHhhhk
.......kHhhhhhHHhhhhsHHhhk
.......kHHhhhHlhhhHSSSHhhk
.......kHHHhHSshhhssSSlHhk
.......kHHHHlsssssssssSHHk
.......kHsHHsskksssskssHk
.......kHsHHsksskssksksk
........ksHHsssssssssssk
.........kHHSSsssssssSsk
..........kHSssskkksssk
..........kkHSsssssssk...kkkk
.........ktttDkkHHHkkk..kSsshk
.........kttttTDTTTttkkkkssSSk
........ktttTttTTtttttttkkkkk
.......kDttTTtttTttDtttk
.......kDttTkkkkTttDkkkk
......kTDtttttsskktk...k
......kTTktttkssskkk...k
......ktTTkkkkkkbkttk
......ktTtttttttkTttk
......ktTttDttttkTttk
.......kTTDtttttkTTTk
........kkkTTTtkTTTk
.........kTTTTkkDDkk
.........kttwwgkTTTt
.........kkkkkkkkkkk
""",
}
DOTS = {k: v.split("\n")[:-1] for k, v in DOTS.items()}
