"""Kaggriculture 农耕策略智能体(EXP011:ReCurSiON 固定计划)。

基于确定性动作表(route)驱动的逐帧决策,附带多组运行时守卫:
除草修复、饲料应急、仓储空间管理、高端产品抢先卖出、
对手形态识别(羊群流/奶牛流)与针对性反制、终局清算。
"""
import base64
import copy
import json
import math
import zlib


_ACTIONS = json.loads(zlib.decompress(base64.b85decode('c%1EB!EPN#lKd5eXCF*bv^0C8CC-=_S`;X1g;~Kc4D1XBSj-;0dmGHZFUhC(y1P0uBO<Gsq`W%$S$wa%vMMVpGcq#k(?5^?_Umu|`0H;+|MtzNqj%@;-yi+_?Kek%|MkEB^MCID>HdHI@#}B@_1FJ>_`iRB`;GO3Pe(s|_{%TvZm!>aczt_x_ot6PUYy^5cy;%^Pe(sq-dr3BpY9)W{`T^x^Q-%3yuSW;_n%|%m-jzjT)eyc@Z#{d_ZJs$?*H=B#ntuOyANlpzwAeJ_VZf0%h!MY@NW6aNzzY8A1~hD?glu0+Rw=R*VC}rbRK@PA65Ixx7RnfKklAC`-on;e*%5!e(cU`e)w>C_2!qm|G)ikzeeN@&9_a7uFhXyOtVO*aR2rDC2L-F_qVsVlQzWf{NqA5*ejcFH#%~DdvTMz>h-xWfx9n-^LCKyFoO9TK7Y~P$@sZ5d8+DwUNw6x+)Jhspf^m9O{dFSd-SIF*B|yP17}NG@^n3B`io|(zT)%orn8i;_}vs-TwS$h3>)NQV0P2hgHt*{Kh(+X*AID;>xy!C1e~p%SY6MZ>G<j&yB>^|VWgoUQ!_%54iCFH-$H%Vx!Ov5cAxC$wkBfd-APBCq_3~9udXg$-~RH)i<{fatIPk`4IG@9<T=P4Dj(8lP~<U(bKM_09Dy`+I(G#@4kluQrL0?;UK{oGhhKmAyZvEnqxWvyY$NVN=qOAFvHtg2WE};%lk26~zBC9!QL+AL5`Dpkgp&dMU2g7H!u20!v*W!!a(Gr@anuoK$6q*R?I~aurQ_(}1#L8oaFK#ZtPgk<K^0VI9@&-$f|j8?qS-Ql0a>d6S2<b+X}|;=C|h?hgXL#U6Nnz+Odx!EFn^r~+t){QpViA#y9LA7c+LCUoAZx9T-@CJ<?jDZ`%d)s(}qX;=u`g55ByPQ{{cIgE$kra#5lMC7zViq<|&5;i_B{@TZ7`+l{YcsM1ui%?pO>I3E=Ie$%8A7A$BdcSAD~oR&_jhHqs<xQ(t7+)1B#+=4~N=sKt;+_zlQTB@krauv<uWz{&mfVUPN-A%4#YKq5EM0=?j?U$cQ<!#s*@1M@y9)-Xq3a2x_24;$h9=HJWbFP!iEQ0oJaT)z%J943+LK*kCU(TBG`hV;Gh<jZB@BZtxIQ!@KWgqI*XN;Q=|!bQsQl*!dl*Umyv5Ocs=Q91WppN;40MCcD&b6F5kQ1(&|r_IU38@oW8m=S5hIWNXgAA94~waatjJ4OA75_XQXs8~Z2BnNVo%k`XGBZve%vZIueQB#jeJ8KgD={8G|DzmXB+MyBibClI^<U&5u%o~`F*WITvTXXdS_E=;8g*ez_W?o!8h2*dX;3*E=I^eh`6VN;FDnj;@4;zt#1T4hIUo0(%h<vd=#OTe<^}E;*(j)%h5MEzj1y1G4**T@|(CJgUL%m6&MbK!wUKQ+VV6r7grEHL^cBl{ZDhO=o!d-lM5M;0+{54`3VA8JF?Xl9Qxj1733Ej(cT{+k3LXV5oM|vQ#<v@FKmoqq6b|(3LA@0t}H{c*a(jXKGzcYsfP7Z%DA%W?KKz)|jg%r_G!!Zq+>E?3`VS3=C&}@?RZInirL19?rKbgfYdEw*kZ=b!5<FlDdC2W|LyK-!&vjE&SAcBJ^p2ch#m2uo{bG4w^2lvtqDe<vlFm3mS({NMhxyam;YHiSD8leq3{w|Z*MM69w)Q<(7m2#lpB5|HDahtia-+m*Z9OVI@bi$9Y0$cdDO-@teD1jOk4G*1ObyZxQRz&{BSsUv1QWb0uIBctY@}3-GsxgLev}d8ikm)38V7!Qq(rrSw$GARveY~b4B1g0@_^X4RabbBmkhBR@AF53nv$#Q#TD$?#VBtI<QD1MWAm==&_7>0cIQk~C%B^1<Dik2|=z1>~*~W*y#%<MOw>;H=UePWiNw%6h0Akatt%zSR#UpPn|FrsI`SlV{dHH^{9x@f#<h-oO*vqjPr(K=Jk>?}wPlLvgG)~}eT|+Ct11^TCFL&l*v*2_c;%!6o;K3=vp3=x;&Dd>)au6~vIFLiVnHvJ9vA<PB{O-jeGc7=OFjwn75sz~O$yh8yZk|2OAn+i!C3+~yj?B>sUCb^;qR}K6cEFZ=9E}n~O5om#ELxe(gna3hKUjEMswlHVJDMT823)1<!#E;FC@Qa|iype0&E8NMy)cG?Uj6LNV1+VNLsLAGf>WI9Y1K&c1NY_FN(e?@Qa~6{XLhIAX=&fU5k@klawnM8G*zlPcGyL@M3@LRl7+r<GuqIiye2yF2)u&8ev(s<+Tx^R%2V9qqnWff;YKgboAUj1dG+UqnR9}u#gDd&tUhO}q_-*zf92DV*y^OQEAyj(##SUiYiABK5vqQR5T<ODFcWz}a(q$<S)63B!zp6<y$(_vKYlRa$$f%h{UxeAviKt@4ctKM@YF4~MSgx+a6AgXN)$FR;2JoeMSYwHNz=A?{0=8Vum&@C_4W^G-A(MI*_kJ>2@^_~q}}7RhQxHxC(bpxxbwt=6KgKE?Ly2iX%CFKD9%BZc+DBDXfe#C!D4QM>o6i!kYfM~6(7=S8+=;4goLQ$OK+pCvSBS#KA5&U9{M!=rEzGr;Y)GqaO=0Oh^aWVi$<{KrEU=AEgwA*xgWO61|gh3iG>W~IHGEMp~K6?3M@n9K}FvuvBh>HRz#+NX-4wJp(R&ge^34Of<#$0PemjGasmOgKp3vG5q5R)cguh&k{1QhSreJ&<8bMaw}=j(nFMD1Jv~FtBO5bO5HH<Yl<)+_ffvW<3rG^_RS*D5C1#e8l+a@jD>fl{vz{uU+J!teG#6rgDt&ca(xol#ZX_!2IUHKxk3^x(TAk$Xk4Q{dc!J}SwEJhg{RYO_>nRFSo5a=53462o-&ZIG(djZZ1U|udah9$4?7U4rE_UleHq<K-CxKTMg@iqW=4tW%6Z5p3Y>?HQ4V=Ld%KSE*G8fSaVDdOqk2Z6pGz|R=gf@!Q(rpAaT>w2Ds2Lu~kZ^+rvs0ALMW6nx-JP=GzRL6Y?YH493RE*Psby9X-4@;<LPHEhLzqo}el<n?ND(t8X)Q=mOd%6z)deAYx1Dw)zXDqp?6dRAhsK#9D~_Ecro=57;<R~nDE@S+A*W;}#?041Y>Xfq-CDh-!{K4Hrs5lJlh3|K9x2iiG2Vo#E7T=81q%{R8%{#@k7&;dTn)tSgD+&OlG2SvBcL64@M7PM!BL+G6z0>k0nrHi7-iU&fns_$0?-B3MQNR5)y6XGXKIej;z8Tk?DkUBu~?xc0mO~+`{IM6y6V1e&wW~|-B93BtqT@8Qt`+BY9oz{ov4b5KFpLSfN9*77((MFx=#quJ%yY^`H?QTx{r4$)X1*J`byb^y6DS)tQ4O2khsty)8HuYrB$yDA=;pAK#|6yZ#y*7Icm7C^G20htl}v>NLynElk0!bTyp`}>DYIK24|ZJGUXAr6L)qC6?jAsLd-~zHx_~&x4jPq5#j88#-dBF|4BKBF0!|<eQ0-_?q1}P8i|3OL}$z#i_ArN)T2L*B~Xs}RBs6KxYM*=PGI;Aa@zsec`%}1GKSHLSSXg_4Yp6>6C~=!%`pu0jK$f0lKt^`_B3R-TATx<YJ<C%@~R{n)Dc$2xL#s@HCCl?K%?8$PmcZ~Ew##EEL783Sc5f2D6BEqa^<j8-2q-48u+S*A2(b4=b4W}WC%8LUqg<#v^##HHsz%*_rdH1l?!qUHEn|P>u=&4>Z0w*3vQSI8mq3@-Cdqg^czwQtmX7`HnTN<QT@DaDN?nC6A2Ftv3F=z#WqTDBO)h^PAQziyAehO0wvf#-+vMDxX^n(Uly_e2r!_@guJ0=q75Z;ObH1fUCz{^@vo8-Zb+llJkpNVJoWqZLvO^m7xRT!3G6J-?OnSK`+BUZ*?X%}dHPwZF6u@^v91P>G1#W9T|0@TX3i?1k4|rJM{Z&b(Jptf8+4&c7Zj3?3CI7<<n4lPNaAP}<mHHR!QhgV{sx@Spl<NF^__v)Cm9ggs@0<N@%d6bi~_SqYSAd?uv1)$Sg=P(Qg_{VXKSbp|0pixI2G+kKn3-LUUkAy6(ue4iPR(V=A$bnT=irPKmuw(UV1VnprJumb~7FNR2c+`GF?9ZNP-j`Z!CSJ+UR=@pFyoCqljjm!+^rrPL0b;uZC2{=#xZ?LObv#)g6tYf{ajD&e+?xIHON#o&^&0RrT@5!V@I|sbFNs);PHy{dId{fckzE^Nj3rllCv=Ls^BdxZ4e?v5~`9_+(J8_$=erR;b76oC=|n0exsvGJxcIs29?uZ-P!>cw4iY{pr0VDev)@9V7MdU6cSdU^OmSL}Cyk>F7XL$hp%ziWgIuAbK91;|EigO3y5&J8jW{h3EJKC1unbGKamPdX6bT>V_J!kZktgm>q01B}C3UHrbsiA#NY%r?R{m%-36e{O!OR(}~f6Kp5ehMLcx3lTKr$dFsBQlUAFjn+r#7Rhr%00c`FN8`LeB?=>2?maFY>(T!sf;Fr^#+EGSM^)b4=g#At%6LQl1mdCh00wno7e@l$%NdZW@vtR<)U+Z2GaDj!hq4G$$9)IU;1JS>2)o>Qh5quduuQrDTaxTGmgrFY__`}Y?4DNKWB|tX{H9&V=N<D1lLIN%Otril%99~#9fNYb{6hSW*uv;9&fA575#1aA8&mbTlkAMwC;KNIcm&zMZV!A^J=avmI3rutT<9Kh-PnUg(a)G+$msR$n;4cVe3tUGA>_Ma$5o>~R?*m_rjM>?Nw4<C1q1g9rI3#J#ji1&ch$_H8lK~QLze;|l9bO>RWTSbceQllsXI(Rqq3zi@tbK&j4wEzl*7AdB&rrk_>Sxrj(Oyu#KiDiXQb-3QoWK)!5R0jqI`+{^Oi4M$XP3WWueOe(vf>N_M4bevmrSq^GSRS`1bH^v>jcRha5FF4Bha?-`$6l>GRzd8K292#*HXk`aHNr+`P8o#3JK}kP43dIU_iJ4I1)$T7HGf7tbB=1TA<0t<>5B@eYsc*_Q3IyhritDUml*&PQ>_obuw1R2+qP_+I@gFv<SxHkJ42<!Eetb7~{-D1Uw+cx5McX{fJ;fYOGy4s)pf=m$j2`frn6HTo4KEw2Q;d2*fC}GZulEn0_W+OEm~54)UU;g{NeoOQh}FAOy*s>+aGGIe#5E|D-CKrU>2EXnCOr?w{dvMxd?<v11tt8d0#sJBF~E!H8Yaij@odEdb!)AkB`nqM;$wp?Y^YxzrnPf7aXxZ!gQvcCDAeu-7|e#QRR?b@|MPbfHvgOr`ryG>10ri*!5fr^)E;S;(<aRYsUEiKZVOtrp>iQ6Y!3+|aEr*j#W*4h9uPD;O6#EX9(Gp5gX`N@i5*_$(=?%(x7vrlEQKPmGMzlq&I^LgO#<apd(RauT>Rj05=!5}sE(*R6OhHY9Oa=8uh#FnDtg=KO)qv8u>OP}1Kcxg00Qs>C}};Eg`k{gDNR)JnXQ9a4g|_hFVqwyCVxBUwT<(TCJz9cF1+l?6fY=03rP?eJwc8(9v>fO$utqgi`bzoJX1?ILH_hK)(`0rxlj$lE`_u!4msT8J!;xkO#Es+?4caZYxri$i*v1pb{6et@|rMgId88&9<bL68jTCTgD6C^BYb-h$$>RUD;B1?t9#yflY7jGlk=2FTvYCcGkI&J3Dr2hB-n<EX^y45_WRP9Y&x3Lv9TW7{O^Lk=i+j9o+;9BENKe2K8E`MDLy<~3sSw@sMB0kgZ^l;-Y}w`IJERQWH+X{Tk9QBDbkTXUdb95f>k@pD_=!eiQ|cgN;XQ&UHfOl=p$M`R$c&hOLFI{o%dGOXz0Ni{TF`?N$u3y`MeKeG#)*<4EC3hrdu1v@OE1W3T^FAe(=X<H);z%-~KF95@MYsR%o!hW&~f{K%VmMRJ87&~aA2AQQy$M*E5G{}V0uHFrkvh2I$7#e&+8J$aG{CwLG_Exo6!>H)*NWhowfr<*UR9FMYzpW6Wk^#5Zza1(Pj`gMR+q86to5f3`YE@P+#9`C}XZ1=Zf&gT2g(=akr`SlRD+(K5xS2&&yVdUNIYFa6B0@6MbY%vwZVO1E5>#uL7S0*mNkW~>dGVsA&|+EeT!DU9=M$2p7H_`M3h-vjShqxSQE2VbB)qpN7ewuytYc^bR28AY+~GG1rQ|seP$<#v;BpTVGxll@97%|?BLowj3&v~%f`K^pylO7E7za~g!C3Vrz;~_~2~h;(%1wLFIN{b+VX4CMsGvxo785aOH1XvC5cO9R9w*I+n?mIU820}SmO`HfvSQLE!97)k%noN|cVSgvV{sG`h0y!R1(oLJK*Zx%>YtRGJpp$IVqmrE0$I4{fkFkhtfVv_dT2vOGXGg!c9{}nwaCSb`{wdbnG+VUo+P3`x-WzF6I!L9RVbOap~0BKVO9pLW>?>4x$-bX@Wn_n=`15Jcz>T~%2Xm3@RAuo^F?Gr{3aoQPv^Qu<iPu$RUvv?78cjg3c8fi5vBKeRywoC>heK>n5h%YDw2<tfzCc2>`O;qat!Jvb6Ke3Wwq6LJ@c?dLRv>$9oiR<PFJQSL?9T#R!{K!2*?d0R>ZV}9}_Ky4duxNHbXer%3x^U(iK$3a?M!1B&RC&EFVw)cMwfs@Ssj&*%M)_C?-UL6Du+&1o<48fTPPuJOtmSBs_OwU0NxH-d0_k5FS*4XNe7kSY8MLM(seSv^AQ8KsaY!nF|FZ)sQ0^sxSBRf^~O%91h3-w1Z6}ZOi(dEl0ENf;Nn<_Z@sKZoak~%<rm9a7@p&7vCTL^oTWw2>RTx=8$5g;%~`zF0lzXTBb7y$)5*iibWWPb*#4UzGir_gSlEvi{2aW@&JEEJI^5*&WE6r(c|1kE~-_1uP`=TWP><aYDe|x;Q8s|>iX>w?9)J~P>!ElV?gSzrbcC{m#L!HYkNHC?#%8}t5SUUGAC!EO;!%raH#uYI+Z?+DGXu=&-ZasOPI?zqMIZ9#~Bd-OfFQl+zH-m%Q5h2A+STDTm^A%WWs?d{CjRbwa&95)+qTN$<ZFL`y~LZT|7J?1v^hfg^H#bKcm$bYtc_VJj>Dny(Y83xm~2A8^eE~)JoeTqR0><$<49WK|-MyP734eJ1u4r%M_(OAXG-_x+;6RLDC0J8gq6eDc1v|tll_3LK`k{Vg#0NE2Xbc-Gko{&oq@F@|HW5Tr46+d1~S{1Z6a7nviBTIXJM^FS6*c#R%KA&ILQfxd}rtg#T)oH*&!8E~LC!Cy|UDNk0BvEhmTUW#|RXPcu-i4GpTmi3zM=hF*t8d0ujjT@~I>kW2_A45PVIis0Ldc&Tk+uHb7gt+icCZt!@J{aCn^W)=sb!R!FkX9>8sQ!xHQll@<+*m_)KzrU(Ab`~DzlGRn^L-Q$8vxe!c`kIkY6!;xXI&Q@pbWdv@9ts7#^xG2YxGr6#2O_<}71QT)3JxXXjM=gyn#(cygLFI8Xg`_%z@DowIAhbHRpMO?v`Zdh<w!`bOHoz3LtR;~B%MAk0Qt5-@SSmy2whHM5*dgcp~1E)=Ikd28YzkNlH{onS`N8ng~y%I<Wn!TkKj$RVL_}w%8JsG15|PmDPgCnLowwKA1<%n{Bq|`-hN0Kv__e9E-%z#)5hV7*L_rY?^&j5BV>W|w8de~oE8X83<7|={ricz%e{q&y~5KL`MS}HpH)%lF7)b&9*$!J$`BuXmg0}}2zI(Uiu_EZVbK!dK}ncx3i(L#WY-J>^g?Xq6XXwg9u<O%hy9p(kLxlnVJ?<v!gr=hBQGG(L7)#D^vTaZ>B@CtY8{eLq_ore!rFVGopI``NoI)SZk!CyBA293DDBaTKE-`R>)OYG?2q)EL|7w|DgHO2bO<9ueGsf7P>S;s>h#{dSXhJ?UenL^w_I?^E}b?E<|Ux{J7f(HVfCgL9(VUluz@VHC*;eJ8IUN|!ezkYSc9Y%;M-gjF3l4WXy;Z7@Ja+WtX;+ijy8*sR%f*_*jht`@*W6`fTUnL7^3aom^9!}TX3p?o2boV2N9L+mGT9m47FMSZ3$s)NxUG|T{^HLBzDS)COO>&)Y@0-%<<J(AvQz|9Z{z&gnXu3@3S(l^!Q2p)Cn961a(<XJ!0k}(i2h6;BbK>4GIh;1%@+R(%@PpJkgw$j)|+FW{v1!P1{Z)2*)lb{cKHz-nL#QD8iVGvFezaOk#{qbn%iQ9ek)O3*54pQ#v&yluy(=8t<-@a}K3oT>MDQ+No;mq3i<E1JZ*qnz1ULVy@Ga*u`!sfn-ET<kK<~2qQz9OhWtps6kIXGIqbEW%G{bezVH-Nj8gLNV)d*0L|G-Z%lwDc<%Sj9?wHCsr*Sh0|!v87%>d{cD}3w&>{a`P7xH+I|MOU&cTwNunZASjCzkP$Cuc55nNTD1{vrPpnrB5C!9F^)inzvly)SWDF6*C0hJS*kh&Kc;LtfmYV%sgx>1<_dE%YUlgcEjZ)m$wK*X9_Yb+5d);X1`6S4fw`W8G+0|~I_kY(kEksBd*NkpL#9gCW69i+?{lf|7)&?*%JDwc9Vk3~oUwEKlDsg+&{wp|KW=#_?S_aa^DY1RqX7aymGNo5E;VArv-YK@3k)nT-}nhHZ}UApa@v_|0^)r8WB=0(eZ;_YqSXoPH<+7XhMArppF+0Z?#4!_A&W&UA2676cZCor=O{>n9N&H{@$DK)96d!)qFbs4yH1sS$KZ>3Q%;gP1&l3lee)Silb|D&E09Us+FRv}La&rT_X6;fJVhfjuq%QL>3Qym6?jEPCl>u%AOhX5~OMz&3Iq&3EvvN~R?(JBi-0g$Q1;;=7*-yPL!LMl9v0P={0EHuuoqTRR-dKjB<{_uq+N>`yj72e%d>?|SLr>zxp>z|QR1@W#@jWbvsp`Q*xq+>E7`=!f)8&kH-Vm94P4{c*lxLv7UR<9kW9Mc3=sfts^&>|8guiO>Z-6*PY3k-?=a3@Ob6dD=~W5och7g&S}%$*XE!r|KsA{H#6xFR-QidpNUH#oP72TkV`KDCM%D&H%r6gL9UyC&WH6g)R(9~L&b+R9RZI-Seku{@@-sT5~6j}bIwK-gl{n$2a#AJZM7+y{dHhmGDKG3&U3QfNQEpfKuEqQ&3>lsK#XT>CK&=0M;!b@531uG~;UXxwGB>e~dy`C{5Z$jfoEagYFL!)77|3KCh{5<=X8qh%YuFifa_VS~hcqy+VDRzlgP7zmJfb$Ev7ElSV@<kQNdnsDa(<y{Ff5GA<t<uEq);xpb$4}yy=0sxP3NJJH{#tMmsbFo>}FOxta=p{>+=Q1L>4$&lPj9cs>_#M=WWk1Kmd(Yyz-2I{smc_i>eweJCiS2IeNt6xseJt=sR|U8krWTPzPh;y#(6y0;y)t``2hI#n6UV>FrQ`;s(-0}~p+uRs>VKs&HLccVsbVO{{qbSX4!M~e;%`oMWxnAEB-gX+C<)MNJVDrZDn&tC!Ty^26e5BKLvc4FsnGAMk{0i?ngue9NJ*))g)-ni9+E{0FWo83>Ju}soNU5Ur7$84IaqPNv}DB4_Z7F3fb7XP`>3&Auk{G<e72Damy0_#caXuz>+zh+-U)6)h>Y;howh<}=?FlM!;dFo)w5(We#={2@jFXWD?$d3kxa5<a?sh}zd{8J%|KVo@8lr@^jRp_;LNu{<{+?jyaqt6#8XhA{F)|-y88&0kB}YZ4zSQ}&^8S@YR3=-sLI4$O{j(8H^YVZdf`FJT0%_>^aV-4u{J_mGayF5GE~WUaRvNY{7w6lq-slWZ@<A_j)NL8sCd#`STY~Xm&U?t=i&KQn0L1TWQ07%`qxivVCH0i!(r$VNQRc4^p{C*-a$}bG(b}K<a@N1f~sR1o!vyhXV7mD`oGj`9v~KR7rYWJ=Fr>4rZRCybZbdvpTdYi^&v!xE;dh!uNSH@0Iq9*nNQQOkn*e2sKhK8gP@*8O`IWoMuds8a=BsC&<FxkQUV;3OljDkuze~ccFW|a_Z!_0o$E|UG;6m$%rRm-OzF5={9<J`2Ofs-;4ol&ndMFPMS+k^i0v5|7+Nd3aS#u%o_X*KkfjPof-Mlt-^e4u&|ulRjP)1ua6YtBVp~oMDF=>fm1swRcRdSF@s(7DQ6m@5e-Nl3<BWhIfL9d;Udj*nMX^YLrUX~oDAJ{~6bi&m8mR}yN>9TXkVIPoq#lh7j%R6~g#M2Hr`3BUNtYL4B-ErawXyKRX9UVV$BQ>wfd}D-h#p)hm2L0zt<=S?ID8EE%E7muYBwMUC9N4KT{p0nm%%yFTjcE*+9?i^%&8v}f)?f<I6Q`K*`OQC)Fv(XW$H(|O^w?yn4o3if&#pjV{zir*cahBp+XU$hhbluQs}~^4PHXDUxcC?my011NrahISs6kr9O-N+u}IRbO)XP~6p+#O9v@O5?e^3YV0H<9rn-;UTq4&uzYz>m6?4i#JT>7EA7&leQ-zEro{&igTdhE4?EIaS>`$^u`H4)%jF=aw)d8eNCuQW3g10eqbO5n90*>2ji6Pwm99R?Tqvx{mP!U9_xG`Bk+mS-0<8YB^4mFo={{m2VN2DMr)VyX_YPLnTLtBjcsu`-%@dG_W21C(YPz-KWk+?*95C1p<Lm)SgkPCie7Fr}xb5H7At^~abYifIMD{1AG>vBtmZ%Ot_{xqi6^#GDBO%pD2T`bJ^>OdE2^W+Gav<Ma4uHZRh(pr?953G6g5WRIkJ!d9$IwIf*BgrH!sfOJOS*5a5uON$W>6X-7AO`pt31p`rN2TweAy=;MwQAj%UKYme^|iKo&yY}2BYmJTLq{)uLu)lCOi<@-Wcl4}E#a3pSZ$S6>Vg$CVs?2K#f&{sxg;rqKCwXpJVI|spw=OGAP{JPFrdIul42T2A|yEEpbMq)_F>=!2SPteP>WrK&ktsXlIcwo@b6d0GZ`^Vk)wCaxFrtrnfJi0D>NA=Wm{<_T$O<#8W+L>W?M2p#N^i6pZ8V5k{S?cLbEz6mqVn7=+JAU&`7X^7E!V#dE7-UWB^*N;HBj!&GGR=LO8IVDDvx=+-N%kFV;4KJ>~Rerpym&H>9Ce5a{RDR;u%gEHK{XbVN>CB48{E!$RL<_8<AH=v_RYW6moXSXBN^TxN=65HG)cXi6TLd$Y{w*)#lfiXvqRNHRLsXvTRr_1X#vImY7&_X1tU=$C~uEVy&2&IcYO?bzd%S#Sk3yGjV+xMM^(g9ZXLZ}U_G1t5iyYUy)&#Hbd&Z%bEM^A5egFt2bAkpyTIgXNIEkAej|NC@_Mtjm6vKcS$k*wm5Y1M<y0U$S;eL0<@n$gnm>Xaw`}+e0AfWKY_`Cd334S)w#3Jk<h@hU@Pi<c{PL@}_dJ0FxH301Wl>Pph9q!tFcXyuuQ^h}RPIVS&<_16_VX(V$C|iDWy;WJA9IwCVjwSs<*+)+O&DgiX@vsD;zON|5MNE45<qe*QlTPxr|')).decode('utf-8'))
__version__ = 'EXP011'

_PRICE_FLOOR = 1
_DEMAND_ALPHA = 0.25
_MARKET_PARAMS = {
    "WHEAT": (25, 10000, 400, "sqrt", 0.8, "log", 0.2),
    "CARROT": (35, 10000, 450, "log", 0.2, "sqrt", 0.7),
    "TOMATO": (60, 10000, 200, "linear", 0.4, "sqrt", 0.6),
    "STRAWBERRY": (120, 10000, 100, "sqrt", 0.7, "linear", 1.6),
    "MELON": (250, 10000, 300, "log", 0.2, "sq", 3.6),
    "EGG": (50, 10000, 332, "linear", 0.4, "log", 0.2),
    "MILK": (160, 10000, 122, "sqrt", 0.6, "linear", 1.6),
    "WOOL": (200, 10000, 105, "log", 0.2, "sq", 3.2),
    "FERTILIZER": (100, 10000, 200, "linear", 0.4, "linear", 0.4),
}
_SHOP_PRODUCTS = {
    "BAKERY": ("EGG", "WHEAT"),
    "PIZZA_SHOP": ("MILK", "TOMATO", "WHEAT"),
    "BRUNCH_SPOT": ("EGG", "WHEAT", "STRAWBERRY"),
    "YARN_STORE": ("WOOL",),
    "ICE_CREAM_SHOP": ("STRAWBERRY", "MILK", "WHEAT"),
    "PET_CAFE": ("CARROT",),
    "SMOOTHIE_SHOP": ("STRAWBERRY", "MILK"),
    "FARMERS_MARKET": ("WHEAT", "CARROT", "TOMATO", "STRAWBERRY"),
}
_SELLABLE = tuple(_MARKET_PARAMS)
_LIQUIDATION_ORDER = (
    "CARROT", "EGG", "FERTILIZER", "MELON", "MILK",
    "STRAWBERRY", "TOMATO", "WHEAT", "WOOL",
)
_WEED_STATE = {0: {}, 1: {}}
_WEED_REPLAY_STEPS = 8
_SHIFT_STATE = {
    0: {"last_step": -1, "due_step": -1, "due": {}},
    1: {"last_step": -1, "due_step": -1, "due": {}},
}
_PREEMPT_ENABLED = False
_PREEMPT_FRACTION = 2.0
_PREEMPT_MAX_BATCH = 30
_PREEMPT_MAX_CLONE_DISTANCE = 6
_PREEMPT_MIN_PRICE_RATIO = 0.0
_PREEMPT_MIN_FUTURE_QUANTITY = 4
_PREEMPT_START = 120
_PREEMPT_STOP = 680
_PREMIUM = ("STRAWBERRY", "MELON", "MILK", "WOOL")


def _get(value, key, default=None):
    if isinstance(value, dict):
        return value.get(key, default)
    getter = getattr(value, "get", None)
    if callable(getter):
        return getter(key, default)
    return getattr(value, key, default)


def _copy_action(action):
    action = copy.deepcopy(action or {})
    return {
        "farmer": list(action.get("farmer") or ["PASS"]),
        "hands": [list(order or ["PASS"]) for order in (action.get("hands") or [])],
        "market": [list(order) for order in (action.get("market") or [])],
    }


def _seat(obs):
    return 1 if int(_get(obs, "player", 0) or 0) == 1 else 0


def _farm(obs, seat):
    farms = list(_get(obs, "farms", []) or [])
    return farms[seat] if seat < len(farms) else {}


def _align_hands(action, obs):
    action = _copy_action(action)
    expected = len(_get(_farm(obs, _seat(obs)), "hands", []) or [])
    hands = list(action.get("hands") or [])
    if len(hands) < expected:
        hands.extend([["PASS"] for _ in range(expected - len(hands))])
    action["hands"] = [list(order or ["PASS"]) for order in hands[:expected]]
    return action


def _shed_access(size):
    half = size // 2
    return {
        (half - 1, half - 1), (half, half - 1),
        (half - 1, half), (half, half),
    }


def _projected_shed(obs, action):
    farm = _farm(obs, _seat(obs))
    private = _get(obs, "private", {}) or {}
    projected = {
        key: max(0, int(value or 0))
        for key, value in dict(_get(private, "shed", {}) or {}).items()
    }
    inventories = list(_get(private, "inventories", []) or [])
    positions = [_get(farm, "farmer", [0, 0]), *list(_get(farm, "hands", []) or [])]
    unit_actions = [action.get("farmer", ["PASS"]), *list(action.get("hands") or [])]
    tiles = list(_get(farm, "tiles", []) or [])
    access = _shed_access(len(tiles) or 10)
    for index, unit_action in enumerate(unit_actions):
        if index >= len(positions) or index >= len(inventories):
            continue
        position = positions[index]
        if not isinstance(position, (list, tuple)) or len(position) < 2:
            continue
        x, y = int(position[0]), int(position[1])
        if (x, y) not in access or not (0 <= y < len(tiles) and 0 <= x < len(tiles[y])):
            continue
        inventory = {key: max(0, int(value or 0)) for key, value in dict(inventories[index] or {}).items()}
        if unit_action and unit_action[0] == "DROP":
            deposits = inventory.items()
        elif unit_action and unit_action[0] == "PLACE" and len(unit_action) >= 2:
            item = unit_action[1]
            tile = tiles[y][x]
            structure = {"COW": "PASTURE", "SHEEP": "PASTURE", "GOOSE": "COOP"}.get(item)
            if structure and isinstance(tile, dict) and tile.get("kind") == structure and not tile.get("animal"):
                continue
            try:
                requested = int(unit_action[2]) if len(unit_action) >= 3 else 1
            except (TypeError, ValueError):
                continue
            deposits = ((item, min(max(0, requested), inventory.get(item, 0))),)
        else:
            continue
        for item, quantity in deposits:
            room = max(0, 100 - sum(projected.values()))
            amount = min(max(0, int(quantity or 0)), room)
            if amount:
                projected[item] = projected.get(item, 0) + amount
    return projected


def _public_signature(farm):
    keys = (
        "WHEAT", "CARROT", "TOMATO", "STRAWBERRY", "MELON",
        "COW", "SHEEP", "GOOSE", "PASTURE", "COOP", "WEED",
    )
    counts = {key: 0 for key in keys}
    for row in (_get(farm, "tiles", []) or []):
        for tile in row if isinstance(row, list) else [row]:
            if not isinstance(tile, dict):
                continue
            for field in ("crop", "animal", "kind"):
                value = str(tile.get(field, "")).upper()
                if value in counts:
                    counts[value] += 1
                    break
    return (
        len(_get(farm, "hands", []) or []),
        len(_get(farm, "unlocked_quadrants", []) or []),
        tuple(counts[key] for key in sorted(counts)),
    )


def _clone_distance(obs):
    farms = list(_get(obs, "farms", []) or [])
    if len(farms) < 2:
        return 10**9
    left, right = _public_signature(farms[0]), _public_signature(farms[1])
    return (
        abs(left[0] - right[0])
        + 3 * abs(left[1] - right[1])
        + sum(abs(a - b) for a, b in zip(left[2], right[2]))
    )


def _shift_state(obs, step):
    seat = _seat(obs)
    state = _SHIFT_STATE[seat]
    if step == 0 or step < int(state.get("last_step", -1)):
        state = {"last_step": step, "due_step": -1, "due": {}}
        _SHIFT_STATE[seat] = state
    state["last_step"] = step
    return state


def _repay_shift(obs, action, step):
    if not _PREEMPT_ENABLED:
        return action
    state = _shift_state(obs, step)
    if int(state.get("due_step", -1)) != step:
        if int(state.get("due_step", -1)) < step:
            state["due_step"], state["due"] = -1, {}
        return action
    due = {item: max(0, int(quantity)) for item, quantity in dict(state.get("due") or {}).items()}
    market = []
    for raw in action.get("market", []) or []:
        order = list(raw)
        if len(order) >= 3 and order[0] == "SELL" and due.get(order[1], 0) > 0:
            item = order[1]
            requested = max(0, int(order[2]))
            reduction = min(requested, due[item])
            requested -= reduction
            due[item] -= reduction
            if requested <= 0:
                continue
            order[2] = requested
        market.append(order)
    action["market"] = market
    state["due_step"], state["due"] = -1, {}
    return action


def _future_sells(step):
    if step + 1 >= len(_ACTIONS):
        return {}
    result = {}
    for raw in (_ACTIONS[step + 1].get("market") or []):
        if len(raw) >= 3 and raw[0] == "SELL" and raw[1] in _PREMIUM:
            result[raw[1]] = result.get(raw[1], 0) + max(0, int(raw[2]))
    return result


def _preempt_shift(obs, action, step):
    if not _PREEMPT_ENABLED or not (_PREEMPT_START <= step < _PREEMPT_STOP):
        return action
    state = _shift_state(obs, step)
    if state.get("due") or _clone_distance(obs) > _PREEMPT_MAX_CLONE_DISTANCE:
        return action
    future = _future_sells(step)
    if not future:
        return action
    market = list(action.get("market") or [])
    if len(market) >= 10:
        return action
    remaining = _projected_shed(obs, action)
    for raw in market:
        if len(raw) >= 3 and raw[0] == "SELL":
            item = raw[1]
            remaining[item] = max(0, int(remaining.get(item, 0) or 0) - max(0, int(raw[2])))
    prices = _get(_get(obs, "market", {}) or {}, "prices", {}) or {}
    shifted = {}
    for item in _PREMIUM:
        future_quantity = max(0, int(future.get(item, 0) or 0))
        if future_quantity < _PREEMPT_MIN_FUTURE_QUANTITY:
            continue
        base_price = float(_MARKET_PARAMS[item][0])
        if float(_get(prices, item, 0) or 0) < base_price * _PREEMPT_MIN_PRICE_RATIO:
            continue
        target = min(
            max(0, int(remaining.get(item, 0) or 0)),
            future_quantity,
            _PREEMPT_MAX_BATCH,
            max(1, int(round(future_quantity * _PREEMPT_FRACTION))),
        )
        if target <= 0 or len(market) >= 10:
            continue
        market.append(["SELL", item, target])
        remaining[item] = max(0, int(remaining.get(item, 0) or 0) - target)
        shifted[item] = target
    if shifted:
        action["market"] = market[:10]
        state["due_step"] = step + 1
        state["due"] = shifted
    return action


def _tile_at(farm, position):
    try:
        x, y = int(position[0]), int(position[1])
        return (_get(farm, "tiles", []) or [])[y][x]
    except (IndexError, TypeError, ValueError):
        return "LOCKED"


def _trace_actor_action(step, actor):
    trace = _ACTIONS[min(max(int(step), 0), len(_ACTIONS) - 1)] or {}
    if actor == "farmer":
        return list(trace.get("farmer") or ["PASS"])
    hands = trace.get("hands", []) or []
    return list(hands[actor] if actor < len(hands) else ["PASS"])


def _weed_repair_action(obs, action, step):
    action = _align_hands(action, obs)
    seat = _seat(obs)
    game = _WEED_STATE[seat]
    if step == 0 or step < game.get("last_step", -1):
        game = {"last_step": step, "active": {}}
        _WEED_STATE[seat] = game
    game["last_step"] = step
    farm = _farm(obs, seat)
    positions = [_get(farm, "farmer"), *list(_get(farm, "hands", []) or [])]
    unit_actions = [action.get("farmer", ["PASS"]), *list(action.get("hands") or [])]
    active = game["active"]

    for actor, transaction in list(active.items()):
        index = 0 if actor == "farmer" else int(actor) + 1
        if index >= len(unit_actions):
            active.pop(actor, None)
            continue
        age = step - transaction["start"]
        if age == 1:
            unit_actions[index] = list(transaction["intended"])
        elif 2 <= age <= 1 + _WEED_REPLAY_STEPS:
            unit_actions[index] = _trace_actor_action(step - 1, actor)
        else:
            active.pop(actor, None)

    for index, (position, intended) in enumerate(zip(positions, unit_actions)):
        actor = "farmer" if index == 0 else index - 1
        if actor in active or not isinstance(intended, list) or not intended:
            continue
        if intended[0] not in ("BUILD_PASTURE", "PLANT"):
            continue
        tile = _tile_at(farm, position)
        if not isinstance(tile, dict) or tile.get("kind") != "WEED":
            continue
        active[actor] = {"start": step, "intended": list(intended)}
        unit_actions[index] = ["DIG"]

    action["farmer"] = unit_actions[0] if unit_actions else ["PASS"]
    action["hands"] = unit_actions[1:]
    return _align_hands(action, obs)



_SHEEP_RIVAL_MARKETS = json.loads(zlib.decompress(base64.b85decode(
    "c-p;M+is&U5d9aPc>von<S}hoHCozKq*c_7M*IJNu~cDG40E%AN|hRs_<}v>%$Z|fuh;D1<MZ!ZcY6AGe9!Xi^4uKy|D}Wcnmr%8CKEn<H9x!_Uk+{G`tfw>+s+=JpPS|_%iaGk&Q0^wKYnT2(`%ORCXa_H?7oNTKV7qP)3)E=?(x1X-k166V)@@_J}dP%ywtCzdq1|vKTQ|B_jH|S+f>1*FMK1(wk5C)J+KpJyHx#R$wGv?TTULI-@C)*q3OEMuYj0sUBuM5pQ^e^Tl*5$h?vO>bLbk+X1ca1(@YPY#7G!#xnpQ4A_!J^>EuBSth-X^Mss0J04yE}Q{FBs5@rl~CvSW?o!TJ<AZu{X0qx=SX|&m4I2dGIn8EsaD-&W=t~BJzav|WD=-=ZUY59SYsmdzy3%W;fI7<X0I(8+b6Pvb+6z|e08QDEET{PV$?SP|i4M|P213nE8;_6zUzA1~P5aLi83L<U1D1&bp<mK4@9!m=C7$K9?AwMl&lhHG5*?kgEg}S;D*^(eCd>wC{-U5O^Ld_5hQATi?WCpCEm8XZ<F|+eTcV&><r$Y%-z@fW1>(Bv1px-5-goHiCX{F5GYrn9hifb{O>C;Rf-4ug(U?`sCw$h-23djb=Z4oPofDqyrCnZ7srio*dq*M(=D)=zTjnYE0N<!nrK`IK^cA8gHDEje!?qLHZms~zs5_zQsAzQ6UI&}I96hR%d$AW6Y9=X8Uq)NmUf`fFCt%{Uk?F~?xsMgk|oX{~VLL^=&>5zV(c&JTsQiN-Zt5BLMc8E?lp$ZcU3l;N^d%QWzVWQe0(PG>NvWRF$<1{2pw3sB*uT8aH4J`9>!*WBHO|cy9n26;H9GZSHI;-eW>J=5=0$<F)GN*3+o*gXqmSapihqFzc7^gX7G*ht~47}e)7e(cDu4IaL28JK(lf;)L6Jnf7H6#+l)UC)TcrTuYdNGqe@wNp*zdw@mohJ#ef><v=t*HjXfi4P(zGof`I}>W!lGQjvY(5)#2b38yRR{E$E*@t!GMf9DTq4Q}1A=p^VC|{ol*~%G75Sq)f<JiOSIl>|QkF?W{ou5@78f%)Ixkw}*kTLkNufIzot4(w(lbh<$i5VBjD^)VmH^z=iye_cM)HObAM6n<cZwPZChjhaz`?4*Y*c;6TX=kZ#!-P?Nrx>uFdDx)b3!Sno*}jiU?W22@0t0>xHXiBB8=byze2@Z*QkAy2B<J@wozf2&B&mGx;#PD@M`T*A)Uxj5w70E_$!tJt=E%N&Glo1n^=PE3G8huMlegI_~GOr_}w%-qt75L@Q2!X7-|Z?8`F7CC5C5J@(sHPuJ`;(VI@-@f3+!o>&1&9#GwiHj_PYDgRMcQ3c8XkF$C?o0KlYLp)wKfSDu*5C^L`9ud{Ed-W|<Uk^;zC3Q~wY)ceKkvYb=w8iXKu6u+P|tD)`6s8S!Z^Yma0IWGhPHTh5lz5xRsba$8T{m&A*!4L2aQC`i0!$X7wxuFpL0hMf{p8"
)).decode("utf-8"))
_R5_ITEMS = ('MELON', 'MILK', 'STRAWBERRY', 'WOOL')
_R5_FRACTION = 1.0
_R5_STATE = {
    0: {"last_step": -1, "target": False},
    1: {"last_step": -1, "target": False},
}


def _rival_livestock(obs):
    seat = _seat(obs)
    farms = list(_get(obs, "farms", []) or [])
    opponent = farms[1 - seat] if len(farms) >= 2 else {}
    cows = sheep = 0
    for row in list(_get(opponent, "tiles", []) or []):
        for tile in list(row or []):
            if not isinstance(tile, dict):
                continue
            cows += int(tile.get("animal") == "COW")
            sheep += int(tile.get("animal") == "SHEEP")
    return cows, sheep


def _is_sheep_flock_rival(obs, step):
    seat = _seat(obs)
    state = _R5_STATE[seat]
    if step == 0 or step < int(state.get("last_step", -1)):
        state = {"last_step": step, "target": False}
        _R5_STATE[seat] = state
    state["last_step"] = step
    if not state.get("target") and step >= 24:
        cows, sheep = _rival_livestock(obs)
        if sheep >= 4 and cows <= 3:
            state["target"] = True
    return bool(state.get("target"))


def _town_demand_at(obs, item, step):
    demand = 1 if item != "FERTILIZER" and step % 24 == 0 else 0
    if step % 4 != 0:
        return demand
    town = _get(obs, "town", {}) or {}
    for shop in list(_get(town, "unlocked_shops", []) or []):
        products = _SHOP_PRODUCTS.get(shop, ())
        if item in products:
            demand += 2 if len(products) == 1 else 1
    return demand


def _pickup_reserve(action, item):
    reserve = 0
    orders = [action.get("farmer", ["PASS"]), *list(action.get("hands") or [])]
    for order in orders:
        if isinstance(order, (list, tuple)) and len(order) >= 2 and order[0] == "PICKUP" and order[1] == item:
            reserve += max(0, int(order[2])) if len(order) >= 3 else 1
    return reserve


def _sheep_rival_counter(obs, action, step):
    if not _is_sheep_flock_rival(obs, step):
        return action
    future = step + 2
    if future >= len(_SHEEP_RIVAL_MARKETS):
        return action
    targets = {}
    for order in _SHEEP_RIVAL_MARKETS[future]:
        if len(order) >= 3 and order[0] == "SELL" and order[1] in _R5_ITEMS:
            targets[order[1]] = targets.get(order[1], 0) + max(0, int(order[2] or 0))
    if not targets:
        return action
    action = _copy_action(action)
    market = [list(order) for order in action.get("market", []) or []]
    shed = dict(_get(_get(obs, "private", {}) or {}, "shed", {}) or {})
    for item in _R5_ITEMS:
        planned = targets.get(item, 0)
        if planned <= 0:
            continue
        # R5A moves this base sale to step+1 only when town demand does not
        # refill the product before it acts.  Counter only that clean case.
        if _town_demand_at(obs, item, step) > 0 or _town_demand_at(obs, item, step + 1) > 0:
            continue
        existing = sum(
            max(0, int(order[2] or 0))
            for order in market
            if len(order) >= 3 and order[0] == "SELL" and order[1] == item
        )
        available = max(
            0,
            int(shed.get(item, 0) or 0)
            - existing
            - _pickup_reserve(action, item),
        )
        quantity = min(
            available,
            max(1, int(round(planned * _R5_FRACTION))),
        )
        if quantity <= 0:
            continue
        current = next(
            (order for order in market if len(order) >= 3 and order[0] == "SELL" and order[1] == item),
            None,
        )
        if current is not None:
            current[2] = max(0, int(current[2] or 0)) + quantity
        elif len(market) < 10:
            market.append(["SELL", item, quantity])
        else:
            continue
    action["market"] = market[:10]
    return action


def _shape(name, value):
    value = max(0.0, float(value))
    if name == "linear":
        return value
    if name == "sq":
        return value * value
    if name == "sqrt":
        return math.sqrt(value)
    if name == "log":
        return math.log1p(value)
    if name == "log10":
        return math.log10(1.0 + value)
    raise ValueError(name)


def _market_price(item, inventory):
    base, equilibrium, scale, below_func, below_target, above_func, above_target = _MARKET_PARAMS[item]
    if inventory < equilibrium:
        amplitude = below_target * base / _shape(below_func, scale)
        price = base + amplitude * _shape(below_func, equilibrium - inventory)
    else:
        amplitude = above_target * base / _shape(above_func, scale)
        price = base - amplitude * _shape(above_func, inventory - equilibrium)
    return max(_PRICE_FLOOR, int(round(price)))


def _is_sell(order):
    return (
        isinstance(order, (list, tuple))
        and len(order) >= 3
        and order[0] == "SELL"
        and order[1] in _MARKET_PARAMS
    )


def _impact_score(obs, order):
    if not _is_sell(order):
        return float("-inf")
    item = str(order[1])
    try:
        quantity = max(0, int(order[2]))
    except (TypeError, ValueError):
        return 0.0
    market = _get(obs, "market", {}) or {}
    inventory = _get(market, "inventory", {}) or {}
    prices = _get(market, "prices", {}) or {}
    current_inventory = int(_get(inventory, item, 10000) or 0)
    current_quote = float(_get(prices, item, _market_price(item, current_inventory)) or 0)
    later_quote = float(_market_price(item, current_inventory + quantity))
    return float(quantity) * max(0.0, current_quote - later_quote)


def _demand_per_day(obs, configuration, item):
    town = _get(obs, "town", {}) or {}
    shops = list(_get(town, "unlocked_shops", []) or [])
    turns_per_day = int(_get(configuration, "turnsPerDay", 24) or 24)
    shop_interval = max(1, int(_get(configuration, "townShopSellInterval", 4) or 4))
    demand = 0.0
    for shop in shops:
        products = _SHOP_PRODUCTS.get(shop, ())
        if item in products:
            demand += (turns_per_day / shop_interval) * (2 if len(products) == 1 else 1)
    if item != "FERTILIZER":
        center_interval = max(1, int(_get(configuration, "townCenterSellInterval", 24) or 24))
        demand += turns_per_day / center_interval
    return demand


def _order_score(obs, configuration, order):
    score = _impact_score(obs, order)
    if score <= 0 or not _is_sell(order):
        return score
    item = str(order[1])
    quantity = max(0, int(order[2]))
    market = _get(obs, "market", {}) or {}
    inventory = _get(market, "inventory", {}) or {}
    current_inventory = int(_get(inventory, item, 10000) or 0)
    demand = max(0.25, _demand_per_day(obs, configuration, item))
    excess = max(0.0, current_inventory + quantity - 10000)
    urgency = min(1.0, (excess / demand) / 10.0)
    return score * (1.0 + _DEMAND_ALPHA * urgency)


def _rank_sell_slots(obs, action, configuration):
    action = _copy_action(action)
    market = list(action.get("market") or [])
    rows = [
        (_order_score(obs, configuration, order), -index, list(order))
        for index, order in enumerate(market)
        if _is_sell(order)
    ]
    if len(rows) < 2:
        return action
    rows.sort(reverse=True)
    ranked = iter(row[2] for row in rows)
    action["market"] = [next(ranked) if _is_sell(order) else order for order in market]
    return action


def _terminal_liquidation(obs, action, step):
    if step < 716:
        return action
    action = _copy_action(action)
    shed = _get(_get(obs, "private", {}) or {}, "shed", {}) or {}
    planned = {item: 0 for item in _SELLABLE}
    for order in action.get("market", []):
        if _is_sell(order):
            planned[str(order[1])] += max(0, int(order[2]))
    for item in _LIQUIDATION_ORDER:
        available = max(0, int(_get(shed, item, 0) or 0))
        extra = available if step >= 718 else max(0, available - planned[item])
        if extra and len(action["market"]) < 10:
            action["market"].append(["SELL", item, extra])
    return action



_CATTLE_RIVAL_MARKETS = json.loads(zlib.decompress(base64.b85decode(
    "c-q}u&2HN;41O1%eF$a8KgYE7&|qm(xE+eF5cd9Wv35zD*d`^CqMcws4}~q$6h(ggNK1Ktf6wl>eV6&1_s`9*w?CW5?Zal5<=O52HOt-P^7DPyJ)PZn?z+2=%dhv{<|WJP(dCD3w|~rX_#Xb$@9%!yzMP(@{Ku{L?77?RP8W;Mi|2pD!)`o|9ty}%tG{pce{}uJcDMcA^`CQ~ro2YAjxLauC7d^zU&-~VZ|yM$gOS7BZu)+2w_FyQ)1Hfl!1^@R;SD$Al-8fR3}dLlBN`-gK2G5IrQf{XbbbGJoCWzV^Z^_aFgc;IJln`Up0;O#m5Sh`gEKtYWWV2?dD(9Bc$eW~osZ9*5=%-N1!V0Lt;~1^U5ZMWnLriY!%!`K5R&Z?mS=@@%z_m@;bBxiY<E8~!&_MRJW5Jj892ATz_Y*9PFk3NLc|UB@(r=B4EVJ$ty1hmD2B?|6EhYhT9ux-Mhh#W;grG#dDJRs2i|a6t=jX${3AZ;l%#kF8qDz|qpJ{>$ON%Q4=M(02|!O~XkJW4Y=TZCp^9M&E{TNh>5U?)4~6r?1p7@qEFj+%-XJ7p!4|f15boIt6nt_9VI>%B?b7Ljd`V~vH9i7yK6r<pju8npJE+c|Y69|dl>&6U&vNIGXB#}S@q~ewiwh-6c6reH*~r?+RIOnkA!1xSoT3e^mBLS0gcqfcnmf5_JpxX<v~OY+9%a>$+GL_{)p$soy7h7_YZTJJ(YGooHbN!hiy)S7F65lJQ~_!%6Rw}rKbWU@Aoyqpg<11sdK83N+(OYRZ!NXVO6o|A$(j399*GLgXMUhGdcfJeVU)lSyN7+Sow{0mxx_%jY#t)URFq3Vt&qUQ8nc?@ZS_PX{bdUvQ8dV^@D<b8kr=NPeBPGnLurzcoRy2Mg`*iz5W`s)Sj$k8KHA@aiZEcK=k^E5jY*T0k;@tdM=ZUZaXQ6&#B{`YO>02-5>tK6Cb*W0QalhQbrb*ReN2WctH4?n(3M0AlBeq&`<xoevPi~5{aZj|TTx~&MWaD9dX>&G$kDYue@P}O=`6>fw5_FtT|y*k3su0%2ehv|z@KXw`1fT!cL|^icKrDJUgF=T(S}>iH&1gN^;YzIpp&?ls6uLtQV3;q5lpv6%2czxv^8jWsZA2aIL(*s(gOb6HDjn%2B9`~N?*FRFjlp!kl}PjAHW$c)=T!cctH``zFlG$1A8xu@CVogUhNhdJZX$_<Fa0!d)4XuI|Zr^q@z^NdrDe_b~{n<Sr8b9JvSrex6u%ivca*{wvf(olm!Z95yxw<k@NG}r>uyV_Zg6N7V&G4aW4^!w3k=pfG09VoJf%(85qafx`bMQ;(dD8gYwdif&|@Z41z|md6Z@~!eXw~u3wbznALcE8eP!FEr|UX>1QMwY<G{IiN|-hvFNk&+^r7LR<mZ$M8R}fr*K)vlnt7Ko!gl&xWcC}OWG;Yz7UjI=xMn%c~}d`xM>3WRU8W^28{NyCo38+I}$1E0V=3c#os0+tO-qcTZJ$IE8fD+uSH_%=Ip-+IrZ~{oP?`7*Y?9}{pw=<N*c=Yxr$z^ih8+~h)jq{q@qWh!lmHptnkHC!?cc`Ce0ZrO6c$@fS#mis90_Dy2{|gfdzU+l|C}{l~vwn_rX9}&&2mo$amNpOlM&sG*@jo$CnPPj>H5s*N;Nv`K?e~m)uSfaxg_#y0wVdLWYQ@AB_2^$Lg+dt01*gtNSo9?NmxIkV#=S%=HFc_<<!`R^xCI7K7Ro*@JwMAXof=0lB3G{C{)tY>PDWI2CXXeoT5QUp`SSbJ~b`hBWq*6f~AjCK%}>pzSFj2Kv8<5=ij"
)).decode("utf-8"))
_MD_FRACTION = 2.0
_ROOM_GUARD_ENABLED = True
_FEED_GUARD_ENABLED = False
_MD_ITEMS = ("MELON", "MILK", "STRAWBERRY", "WOOL")
_MD_STATE = {
    0: {"last_step": -1, "target": False},
    1: {"last_step": -1, "target": False},
}
_FEED_RESCUE_STATE = {
    0: {"last_step": -1, "day": -1, "active": {}},
    1: {"last_step": -1, "day": -1, "active": {}},
}
_ROOM_EVAC_STATE = {
    0: {"last_step": -1, "day": -1, "active": None},
    1: {"last_step": -1, "day": -1, "active": None},
}


def _rival_farm_profile(obs):
    seat = _seat(obs)
    farms = list(_get(obs, "farms", []) or [])
    opponent = farms[1 - seat] if len(farms) >= 2 else {}
    cows = sheep = 0
    for row in list(_get(opponent, "tiles", []) or []):
        for tile in list(row or []):
            if not isinstance(tile, dict):
                continue
            cows += int(tile.get("animal") == "COW")
            sheep += int(tile.get("animal") == "SHEEP")
    quadrants = len(_get(opponent, "unlocked_quadrants", []) or [])
    return cows, sheep, quadrants


def _is_cattle_farm_rival(obs, step):
    seat = _seat(obs)
    state = _MD_STATE[seat]
    if step == 0 or step < int(state.get("last_step", -1)):
        state = {"last_step": step, "target": False}
        _MD_STATE[seat] = state
    state["last_step"] = step
    if not state.get("target") and step >= 160:
        cows, sheep, quadrants = _rival_farm_profile(obs)
        if (quadrants >= 2 and cows >= 4 and sheep <= 2) or cows >= 9:
            state["target"] = True
    return bool(state.get("target"))


def _pickup_reserve_2(action, item):
    reserve = 0
    for order in [action.get("farmer", ["PASS"]), *list(action.get("hands") or [])]:
        if isinstance(order, (list, tuple)) and len(order) >= 2 and order[0] == "PICKUP" and order[1] == item:
            reserve += max(0, int(order[2])) if len(order) >= 3 else 1
    return reserve


def _cattle_rival_counter(obs, action, step):
    if _MD_FRACTION <= 0 or not _is_cattle_farm_rival(obs, step) or step + 1 >= len(_CATTLE_RIVAL_MARKETS):
        return action
    targets = {}
    for order in _CATTLE_RIVAL_MARKETS[step + 1]:
        if len(order) >= 3 and order[0] == "SELL" and order[1] in _MD_ITEMS:
            targets[order[1]] = targets.get(order[1], 0) + max(0, int(order[2] or 0))
    if not targets:
        return action
    action = _copy_action(action)
    market = [list(order) for order in (action.get("market") or [])]
    shed = dict(_get(_get(obs, "private", {}) or {}, "shed", {}) or {})
    for item in _MD_ITEMS:
        target = targets.get(item, 0)
        if target <= 0:
            continue
        existing_quantity = sum(
            max(0, int(order[2] or 0))
            for order in market
            if len(order) >= 3 and order[0] == "SELL" and order[1] == item
        )
        available = max(
            0,
            int(shed.get(item, 0) or 0)
            - existing_quantity
            - _pickup_reserve_2(action, item),
        )
        quantity = min(available, max(1, int(round(target * _MD_FRACTION))))
        if quantity <= 0:
            continue
        existing = next(
            (order for order in market if len(order) >= 3 and order[0] == "SELL" and order[1] == item),
            None,
        )
        if existing is not None:
            existing[2] = max(0, int(existing[2] or 0)) + quantity
        elif len(market) < 10:
            market.append(["SELL", item, quantity])
        else:
            continue
    action["market"] = market[:10]
    return action


def _step_toward(position, target):
    x, y = int(position[0]), int(position[1])
    tx, ty = int(target[0]), int(target[1])
    if x < tx:
        return ["EAST"]
    if x > tx:
        return ["WEST"]
    if y < ty:
        return ["SOUTH"]
    if y > ty:
        return ["NORTH"]
    return ["PASS"]


def _feed_guard(obs, action, step):
    hour = int(_get(obs, "hour", 0) or 0)
    day = int(_get(obs, "day", step // 24) or 0)
    if not _FEED_GUARD_ENABLED or hour < 18:
        return action
    action = _align_hands(action, obs)
    seat = _seat(obs)
    state = _FEED_RESCUE_STATE[seat]
    if step == 0 or step < int(state.get("last_step", -1)) or day != int(state.get("day", -1)):
        state = {"last_step": step, "day": day, "active": {}}
        _FEED_RESCUE_STATE[seat] = state
    state["last_step"] = step
    farm = _farm(obs, seat)
    private = _get(obs, "private", {}) or {}
    positions = [_get(farm, "farmer", [4, 4]), *list(_get(farm, "hands", []) or [])]
    inventories = list(_get(private, "inventories", []) or [])
    orders = [action.get("farmer", ["PASS"]), *list(action.get("hands") or [])]

    threats = []
    for y, row in enumerate(list(_get(farm, "tiles", []) or [])):
        for x, tile in enumerate(list(row or [])):
            if (
                isinstance(tile, dict)
                and tile.get("animal")
                and int(tile.get("consecutive_unfed", 0) or 0) >= 1
                and not tile.get("fed_today", False)
            ):
                threats.append((x, y))
    threat_set = set(threats)
    active = state.setdefault("active", {})
    for actor, target in list(active.items()):
        actor = int(actor)
        if actor >= len(positions) or actor >= len(inventories) or tuple(target) not in threat_set:
            active.pop(actor, None)
            continue
        inventory = dict(inventories[actor] or {})
        if int(inventory.get("WHEAT", 0) or 0) <= 0:
            active.pop(actor, None)
            continue
        if tuple(positions[actor]) == tuple(target):
            orders[actor] = ["FEED"]
        else:
            orders[actor] = _step_toward(positions[actor], target)

    claimed = {tuple(target) for target in active.values()}
    remaining_actions = max(1, 24 - hour)
    for target in threats:
        if target in claimed:
            continue
        if any(
            tuple(position) == target
            and actor < len(orders)
            and orders[actor]
            and orders[actor][0] == "FEED"
            for actor, position in enumerate(positions)
        ):
            continue
        candidates = []
        for actor, position in enumerate(positions):
            if actor in active or actor >= len(inventories):
                continue
            if int(dict(inventories[actor] or {}).get("WHEAT", 0) or 0) <= 0:
                continue
            distance = abs(int(position[0]) - target[0]) + abs(int(position[1]) - target[1])
            if distance + 1 <= remaining_actions:
                candidates.append((distance, actor))
        if not candidates:
            continue
        distance, actor = min(candidates)
        # Do not seize a worker early; start only at the last safe moment.
        if distance + 1 < remaining_actions:
            continue
        active[actor] = list(target)
        claimed.add(target)
        orders[actor] = ["FEED"] if distance == 0 else _step_toward(positions[actor], target)
    action["farmer"] = orders[0] if orders else ["PASS"]
    action["hands"] = orders[1:]
    return action


def _room_evac(obs, action, step):
    if not _ROOM_GUARD_ENABLED or step < 648:
        return action
    hour = int(_get(obs, "hour", 0) or 0)
    day = int(_get(obs, "day", step // 24) or 0)
    seat = _seat(obs)
    state = _ROOM_EVAC_STATE[seat]
    if step == 0 or step < int(state.get("last_step", -1)) or day != int(state.get("day", -1)):
        state = {"last_step": step, "day": day, "active": None}
        _ROOM_EVAC_STATE[seat] = state
    state["last_step"] = step
    if hour < 21:
        return action
    action = _align_hands(action, obs)
    farm = _farm(obs, seat)
    private = _get(obs, "private", {}) or {}
    positions = [_get(farm, "farmer", [4, 4]), *list(_get(farm, "hands", []) or [])]
    inventories = [dict(value or {}) for value in list(_get(private, "inventories", []) or [])]
    orders = [action.get("farmer", ["PASS"]), *list(action.get("hands") or [])]
    shed = dict(_get(private, "shed", {}) or {})
    total = sum(max(0, int(value or 0)) for value in shed.values()) + sum(
        max(0, int(value or 0)) for inventory in inventories for value in inventory.values()
    )
    access = _shed_access(len(_get(farm, "tiles", []) or []) or 10)
    if hour == 21 and state.get("active") is None and total > 100:
        candidates = []
        for actor, (position, inventory) in enumerate(zip(positions, inventories)):
            saleable = sum(max(0, int(inventory.get(item, 0) or 0)) for item in _SELLABLE)
            if saleable <= 0 or actor >= len(orders) or (orders[actor] and orders[actor][0] != "PASS"):
                continue
            target = min(access, key=lambda point: abs(int(position[0]) - point[0]) + abs(int(position[1]) - point[1]))
            distance = abs(int(position[0]) - target[0]) + abs(int(position[1]) - target[1])
            if distance <= 2:
                candidates.append((distance, -saleable, actor, target))
        if candidates:
            _, _, actor, target = min(candidates)
            state["active"] = {"actor": actor, "target": list(target)}
    active = state.get("active")
    if active is None:
        return action
    actor = int(active["actor"])
    target = tuple(active["target"])
    if actor >= len(positions) or actor >= len(inventories):
        state["active"] = None
        return action
    if tuple(positions[actor]) != target:
        orders[actor] = _step_toward(positions[actor], target)
    elif hour == 23:
        orders[actor] = ["DROP"]
        market = [list(order) for order in (action.get("market") or [])]
        existing_sales = {}
        for order in market:
            if len(order) >= 3 and order[0] == "SELL":
                existing_sales[order[1]] = existing_sales.get(order[1], 0) + max(0, int(order[2] or 0))
        needed = max(0, total - 100)
        priority = ("WOOL", "MILK", "EGG", "MELON", "STRAWBERRY", "TOMATO", "CARROT", "FERTILIZER", "WHEAT")
        inventory = inventories[actor]
        for item in priority:
            available = max(0, int(inventory.get(item, 0) or 0) - existing_sales.get(item, 0))
            quantity = min(needed, available)
            if quantity <= 0:
                continue
            existing = next(
                (order for order in market if len(order) >= 3 and order[0] == "SELL" and order[1] == item),
                None,
            )
            if existing is not None:
                existing[2] = int(existing[2] or 0) + quantity
            elif len(market) < 10:
                market.append(["SELL", item, quantity])
            else:
                continue
            needed -= quantity
            if needed <= 0:
                break
        action["market"] = market[:10]
    action["farmer"] = orders[0] if orders else ["PASS"]
    action["hands"] = orders[1:]
    return action


def _room_guard(obs, action, step):
    if not _ROOM_GUARD_ENABLED or step % 24 != 23:
        return action
    action = _copy_action(action)
    private = _get(obs, "private", {}) or {}
    shed = {key: max(0, int(value or 0)) for key, value in dict(_get(private, "shed", {}) or {}).items()}
    inventories = [dict(value or {}) for value in list(_get(private, "inventories", []) or [])]
    carried = sum(max(0, int(value or 0)) for inventory in inventories for value in inventory.values())
    farm = _farm(obs, _seat(obs))
    positions = [_get(farm, "farmer", [4, 4]), *list(_get(farm, "hands", []) or [])]
    orders = [action.get("farmer", ["PASS"]), *list(action.get("hands") or [])]
    produced = consumed = 0
    for actor, order in enumerate(orders):
        if actor >= len(positions) or not isinstance(order, list) or not order:
            continue
        tile = _tile_at(farm, positions[actor])
        if order[0] == "HARVEST" and isinstance(tile, dict):
            produced += max(0, int(tile.get("yield_units", 0) or 0))
        elif order[0] == "COLLECT_FERTILIZER" and isinstance(tile, dict) and tile.get("fertilizer_available", False):
            produced += 1
        elif order[0] in ("FEED", "FERTILIZE"):
            consumed += 1
        elif order[0] == "PLACE" and len(order) >= 2 and order[1] in ("GOOSE", "COW", "SHEEP"):
            consumed += 1
    market = [list(order) for order in (action.get("market") or [])]
    planned_sells = {}
    planned_buys = 0
    for order in market:
        if len(order) < 3:
            continue
        quantity = max(0, int(order[2] or 0))
        if order[0] == "SELL":
            planned_sells[order[1]] = planned_sells.get(order[1], 0) + quantity
        elif order[0] in ("BUY_PRODUCT", "BUY_ANIMAL"):
            planned_buys += quantity
    actual_existing_sells = sum(min(shed.get(item, 0), quantity) for item, quantity in planned_sells.items())
    needed = max(
        0,
        sum(shed.values()) + carried + produced - consumed + planned_buys - actual_existing_sells - 100,
    )
    if needed <= 0:
        return action
    # Finished animal products and sale-only crops are safest to liquidate.
    priority = ("WOOL", "MILK", "EGG", "MELON", "STRAWBERRY", "TOMATO", "CARROT", "FERTILIZER", "WHEAT")
    for item in priority:
        already = planned_sells.get(item, 0)
        available = max(0, shed.get(item, 0) - already)
        quantity = min(needed, available)
        if quantity <= 0:
            continue
        existing = next(
            (order for order in market if len(order) >= 3 and order[0] == "SELL" and order[1] == item),
            None,
        )
        if existing is not None:
            existing[2] = int(existing[2] or 0) + quantity
        elif len(market) < 10:
            market.append(["SELL", item, quantity])
        else:
            continue
        planned_sells[item] = already + quantity
        needed -= quantity
        if needed <= 0:
            break
    action["market"] = market[:10]
    return action

def agent(obs):
    try:
        step = min(max(0, int(_get(obs, "step", 0) or 0)), len(_ACTIONS) - 1)
        action = _weed_repair_action(obs, _copy_action(_ACTIONS[step]), step)
        action = _feed_guard(obs, action, step)
        action = _room_evac(obs, action, step)
        action = _repay_shift(obs, action, step)
        action = _rank_sell_slots(obs, action, None)
        action = _preempt_shift(obs, action, step)
        action = _sheep_rival_counter(obs, action, step)
        action = _cattle_rival_counter(obs, action, step)
        action = _room_guard(obs, action, step)
        action = _terminal_liquidation(obs, action, step)
        return _align_hands(action, obs)
    except Exception:
        farm = _farm(obs, _seat(obs))
        return {
            "farmer": ["PASS"],
            "hands": [["PASS"] for _ in (_get(farm, "hands", []) or [])],
            "market": [],
        }

def _kaggle_submission_entrypoint(obs):
    return agent(obs)


# --- 路线分支选择器 ---
# 依据解锁商店组合选择 HIGH/LOW 两条路线之一;
# 两条路线在决策时刻前保持完全一致。
_LOW_ROUTE = _ACTIONS
_HIGH_ROUTE = json.loads(
    zlib.decompress(base64.b85decode('c-rk<U2j`ia{MoP*29pZC@F6mn;RRe85y#@#AYB22FL~hg3ZGuZ^8ceII=`u-cwy&)#uQXCwil4>fZBxx~r?JfBB!2fBWtCzyIy`lYjc<<j2qNZ{Gg;;ripJ&v%=X`_q$u|Ls5j^}oLS&zFyX|Lynx_}hPf`TWbtyY~<Ot9|(K^Iw0x{`vh+*Ec7pCvR@IC#TEi>yPg?n-7!!__*1;{qptp-RAn!$?3)H>z_6^w?ChpE_OfvaCiIm^P5lmzgXYj|KoJpu@CRx{Q2{T{hJn(zWs8t-F*D?(AJ-C?>@bI__X_K_Tg|KK5lMq_HR9#zxC;HlUIR;OkcbIG@lC8fZ6N9*@HdYwd7$=76*NO{1tiEhnwp+n`k^yf1dsTylvKQ^47;cnT}`Ej)(7l-Y<rOzCO-W@UwJ;H`nv`@0Z8*r_J4b5zW6lTs?5<F6WEr<L&49B5D`spZ;%W9DFnD9h=H_a1IA}HcI>cy}5o|nomFax-%zTx8`y`T<uGrMq&D^bh^O)Lz4q`LbHO&TOP+AjM-#3ni*?<qtDpmxYMCKc<y}X?T4_PreIwzgu@MNhVW?RXUjnsw2?)JPCj{0E!D?T{wAMCFocgM449*A-t<A-y<_*`%h~%8eeecuKkhvbe*7h!^s&#U6F#H^Pk%dk)6nOpAD-c{vs>jXuqKnk)VM&#JavAyI@|Y~w_t9Mke@bY#F!SmxxKmBy!rI&pEh@&-rv0cm%}q*(BPF{Vl0vJJB~C5Pq+4@J>eeOIU=(k2Uq#|y<q{q==E>R@4Szzx_6t}f1Nf7Fz*`kabkpng<J76fH4C11n$-2(zeWG-iK*#vp%K+2poIEAZ4x!{FFVAjRpFYK9G3?qW#$6kH$?dI#BVTO17`Efv9hu&p+{W`dnWHcuF4!y=B9B0LK0Pk*zV9Z~hiIA+}}SKI?I*sY-COZ){k<K5hKd<a;03P%9PWt{Voit<WCMhcNnL28(|=_3myFQX?IQ?5dRx$%_53d+X%D^6yTu?LD2dh7cj^U3UV#U%QMAdeK&fh1)S96zMokS^EvMiCP}SWGL8UbkXlozZ4rK=v6WpIb`S@ymKh)j{{u2KKAvo-{E6*0BeM)6Gz@*2tS3K&TRlC2+6naZai4#&T05c(Q7pDl)eCDW)W3D5D%4d+E1eDy^buq;DfPwcYXJlsAJ=9d;={Iqu6Muc6})h(R3_&C<g7|v@ysXnV<_u;e)>G*w?pugN}@<-JncIDu+V=zH+ea_G|QMQ1%f|dC>PyL|4u9eG>y+$6)3h4SJt}H&i0b?SosI)T`O>`q*BO=sdHW9)EZFu-#i@>Kqdv7mjK5XvBQ{ba%b|adUU~S76DM5T>+4;oBh%b2%JtVhs!$vA9118ubl9DC_Pt%*Z(uRlQ4NWT6T?9m~X;S|?Mi$wQbpsM57Qb{}?Edj2>KXM4JlCz}?NUk8RdyS$V62ozUA)NkwSug$Dlgy_@PhE_tX?JY+LZvt1_d0Yi1JQ^MEHL&$uVY0P@9i4aDHD~vQ<5P&2B{l*vRM7FNIMdWu&%l_<wZhPf$tAeGy}fxzi-D%q<9|L*(3kV^?Md0z+xzplx5n4f(W#k(j3P0Jvoas*=vI&o-osh3*Ya*6L{JXKk}m}I56Dy+Z77tci1{H}d`!KsB^auU9;W*)ee9?<`k5kS5_;QwD&w7-C_ln$B7jZj;aIPU2xXjbrVbMex_5!m`F6U|(KkOWD%*e!Gy0?t3OIFI0C}D|Q)7GqpJZm<9?Obao7u99Qp66JUke<wTjf?6%x1MsHIYuGIl*%1YsR_oz!H?%3o=oIHh`;{U3EH=q4?U_00m#Sw|wwJ4mYT037c$~&6}rgd)9+=r_*e`m<Fc64GcWnMV$;J5X}E|l5NdM<-5QX$#zb1PkSs2wu5N$sh(@j@>}f{2>+ndIGzn;N&o|6rr*HCzi0!)U@GD^7Qx6cT#S3l?3;?Q0jz^2MB8M;TO;0fKD2aB#s4djE!jKT52X=r7dIJ8@^Y3a3{c<he45+_ZU4_Y@7S=?uCYHUI!Y<XOCWdl|Ftv^mX5;Gt^0CI<n-_w2n!5sJ#)PFN<b3P9F=~m;Nl1DcQk15lM(UL`<p)>`c%;4LS_Q|8H<PS-gRW(>nz8TcK0hX>vU7lCFuoT7-SUzYcTRInrmC3cyd6hj!)>=e8tt&pPnAfYzu((5xg&3EUmeE;MbGX2xTh?42|msKn7w%$m5W`TSatA_E9P0T3tMvTUkQDHA+Y8+3ziSX7peNVIMTv`Vzq6CUGt<0~UKlW?tJh33LE=h<QPn_h}kR#8+qs61ATA&M;8c!wyy8=hGxu(+CfEa|)=XU}^$umJBW024FLFo53h(!3F3*6Q?V$<r!BDWzbbgYpT`jYrbj!ypmV27p#ll9a5FE^N_U+*}01f?ML#*SQqwBl9FeHM($?aYl!606!Ia#91n4##-~sY`S9A9@4hkJLBm6e^f{H+Evp$YG26Yi0#*SezteQA25K<0_L=TY6B4f%<IFkULp*8{{j*p>jW2X2!2;OUP*W?5x=@3&H~}KQTO}x>f;{I6Hk1C1{3Zcb_{ud~;T4E1><S3NKXC%e0Vi%{B=j~tOx&?V8iNMd3N5$t1RQ*frbM)CjZP<>JK}tFiGRtJG1Q}J8^e`g0mLb~K{!34%=K}pNJxwYBUuQR_N))KNw^u4V2v0!*E}wrm_>Y5zUmOKBewO>S}wE=Wc@z9fjC=IAdJbj)Nyp?@DYD(tQ}37RU5S-twLt=afXIBtA6kt+clEJO|ETazUN(W&)6zpvA%?6y)LW)yHm#sj_K!j2icF|&R3%2Vh~!7juS`z0B-kPdCh~Dt>nv64oeU`u!zJJU$;Ub)5GGrdmeR3P-^rt{8=Dea{h2wu`EJBMHsVpNqAK3i`Qly#67dgOQoS`R%qu;)8U%FL=3xkDoAq|kz{z_$Tk2aP`Vv}e-{hm4#2N$+YNt*<T!Z&FVNfz<3`Y^4HC%|Y{7hFFYa{$DjQAeH<KK|D5n~?_7X)p^bVl6<6X>1w*<B-^<W*dBNz7u4FD}A&{PfYlAzeUXF3E!rR$Q7vSY?gi$ccQZ(d&x9-8zIB<)Vh<B>Lk-tj*m*FGXg9`<Fq3N))0alx3yxsh(3woXmfqB+C33qRcJDMXx1L?Knk*8&qpmK<7Hyel0lpKJoEq}v|RFEq?iHO|zg)CCcFm?)$HO%pA`NsdNR6&gUxLXficYRySW69wENqYSwO2edg7LjJN*FB!qkU!GOb5e}KW6r?07GHf};N2fsS(R-S14tA{P@aNZ4k!uZ{JOMwE{QN8ldpc4TeWBK$u7W5<E=TZnYb#BAs%QBs%T7&IVPxC18!~ctWu>)Hc!6aXP*cH>*7HJR@^Yg-C!r5ZOb<_*r&%w|rJ@a?PIis1%LKYwf)7iXpd@!7rZHrR0NfGjvQW~=kr#+G4U9!boes8eIH99+;eZyil^%2WHTg|A*qh@ls&)_W`_YuNpS?=1wiC7;?XBvvBHXMbF+^!zS^z0>&4Y;3snjQh4wJ8UPK4`SP}LoTp&l*CD6AIMvB->5D%}sP#XQq2#)|DRCtN>{hYFH)32-s|qO(^k%b&74=&T#qE;(IIDfa5mj9(Rqm7Bl=FX1WQb{%<uQ0E70jo2X29`KRG@&*7wBe5PA6*@lb1MnZH9!!MsrZaHaEyub$n)PItI_-oZym{kcdP{pix0xX+ERqCsHC<%;R%{o=elmvQG-2qW=3{5A)W@BHpd53ku&b2t2sQ9pRlx)URb#j3_Z6yqEzJoL{n3LQp#dh(z!J4oRRKe<kmPIttc3#&vI=J#C$Fja@f02<V~cQAgd|U$$ss~gXr$ZWqXdCUNJUBv%5!<f(FMUEP2djovUJ9YIlh=Hh`;4KWR7$U#pIX(MdGkWmHM!lk+?t34U|L_0^!0lpyTR|qQ<V-GT|Fqmp;@)FnJBPWEn9uk$bP%s*kyA{(6b4CZXl25i|h)EIZ^1byBR$B^*|Am)J2JG`hUlDSU5&GsOWv?X8!r(WLZW`-@~SuCQ24seTVh+ko77@oW+sBLIhQMl@meH-{cT#;_xE;B!n`pP^rcqV?Gt{DgROz1s9J@hDT|pi~DlXT*b|`pZQrGf@FAIx#IqBatLq*j}in?6j*ymAjzkNujb4&EI2?h)%NM+?!5vP?}<>j%#~K7HgteEa-N<vH@lnxNm=~?gu&8s%Xm-vN0oCXSH3ip<rAtik4=Q>=`F`So!HRNtS~c)Z{dZo3Tcr@(v8`LAG%!-Bp1UMPNnU?4^Oz{ACG$QaMzcF@+<<+k>vUQ9~vM!WA!E%37#ZYZ9A8+a^}7E)tDcl{@5#qjpJ<f-#`3P_Fu205i2{GKIZs90Z?`BH{{qRS-oj^X>b8?jRBvZK=8YSB+O60RXE%8fBp1l?A|jmb~BTC^<1jm>oK{v~X)in-Uq_{V4<-Ww%5Zx6p&(g*h)~>crv5euvntw42o?ff15Ew>T{C@%Yay<723Eqig2cLL0T(fT&Q2mBCZnanyP}oSIsFY(+^zTc(LxM3*Xrs`px%V({KQ^C}zQK3y5nOA(Y&YEr9!*DpHh6(>pNTO}y6K@XIM9QZqu^Ia^D&9P3Fhm&KAny&(*^~}YuyqM;U(2N4S`&0-`aeuU8HA*CU0BcgoC`ml=&2jvj$eTIGe$PwyZ;&1JA_9~MdK6=L9SQI(IH~3&gZ)DdHkS;oMj(~XiQeD{<$Hw^tz*i%#+*Q4=Q-g;i8N^~r5)D&C2{O@j!K>f&t%B~^R5jGO%6zETS>}tida#5HtTmaJqmOhJc~g0&74*6Q7i69XC>Wwz82WpP~~rPKrD$5CWzUZ7Wyg^^a%HlZIeN$x1l;9wus{5%;D<FnJa1?3R+h|MNpPbLOo5Hbw{3M6cyS{*1VOj<<*fVa*cT(&YeX+Z6k6kMTeW`j+E2~3+Y@sX^kgmOSI%Z@y?}lKS1|4;7@P7obJN$1bVY_ivuSJhQytvLCZnYv=-RFJY0k~7-c>Uk>W+YxfB*1yLcHIg2hS0pELe_-;`YnxQYny@Z(Keh%AH7=o93sEBbsIgF@U)0w_7Me@fEQux$RO_!8m-^>uO#+I8^k@TF5B$IHgoTCBiLd)Wn!p}Bc6^nJsi=6Z`MXj4h~Ch2UzVfTW?b<Kb(b3oa(iORojW0O+ooz#Ku;QZLp?!ikd!`ZcbDfFa?={r#@CZ(u52U#Hxxb-`Q94HJ)UH5@ZZB&zn=|=Hz_t!32;IoGCBLn#`^v05+os2|~y%K4iuR}oY@EJ_$dF^^nEpno<J}UY4Y;yy15XM4h>jQHY@^#bN@qoq;PL~`8ZY|xf18P<_Y<vkYElk}cJQ+PIkPZr`ksCpT-i|Dz1Opaf<cb%YLgAz&gh$U}fqr1g^0)IBnV7J=Dv@#(tAGeI2FFX$-HQ%t4X*82WAmmYi5c9IZ~KL(g-m*IHJ=`v7w>@-V$@CmA_fpSrWb4)K%Bq`vy$Vld=KK<z-S%2tDb}H!FZm6DG$@n&#FW{FZp~cb3FjW#vI~K-xdWu%c#P^U<1tT<@mwC98<)gCiIA~z}DOphKJnl8BPrYwOFcQ?>foaU5TTtC;&WrGWLa5G_cb<2P#{@<5CqL`-uM<b(AREwIX~<CAHKasF#>qI+gtx`y;W>6R~BVvSiUR+GQTrw_DG9b!aQ=p=?cqAh)Y3Vrz^uqv{i?0{cv^tOiGeMN=wvOoQ36eV*IhYe#pDZXe-7KU{yAPFtZ+;e}Djfs2B%<Cf8CSna|=6$_<G4sk)%;5&Z2nVEQ3eY&GA{VJ_PTWvOQkV&lxfR$u0i^zRaBm5e`qLCB`buw}4v^3Ia2cP!hFe*FFPYe<h?&QF|+F1%v6Eum)XzWg>2YBSnRV#%*njG(DJ>Y#K4hQH;93Uz!<MVDdo+Pro1cLcq4Xf;V(G2R9%-r}c5Upp_SWI#<^CC*e!?8Rl#i*WG%P_VRnTm`EN3DWgS%Xw7+O;E4WVR|mp%+)xb@_6s)~AD|k_kl}HXVlHPF~I>0$seU<v3AIf|#b&SHg9K#(zgylGtVA1pbYwZoVp|HBkWyblYdkuCfb92r`m<C*GkXfjwqz96QAcyg3(A;Tg8&mP=_)wD@7qQsSjVG@W^t<&=2Fv1CRj{^&b7m-i*bkG6$}OGPLffkWsb>rVt;2$)2zKUH>-xZZC5YfU;|T~cs)ap#JqWt8)=HR(?3=QC=F<WL7%L^fqZt&1VmkwRU5k`mmvxcx>cf}D3{CAzt61xgy0-sEY+Bb&)*ab(~J=fW3H2e$MWC{y^Rgk_zJ1Rf@N%A}5%k*Vcc6|R5)usL@kjZ)EAF}TP%S)(ylUR;F;flu%}jnz0p_8fp;XDXQN;%!qT?J(o%0ZLmgDY$tUa(G4EMpQP@m<HcKI4E<d3raP4(UbGzlr_QJhygv^rZn8rrCQJ$veZPliTj-SSJhfN@=A1);LH*!En=ps@{uSvrpX1akfalvCt{ivCK5v=YOGZ~#ev0DOO%sLj#4`%#1&61icQ#4HUU@n1+m(aK$KOUL0jqzgTAB);WDDjG>pgz0`!8DrUV8rl_W(){nl2;c8Zm-!hCq5mX$u>tDB>IS}5F{9~!D~1%XwLtb${RRT3kYPZ1T~^6+a<rAm4ASWq&d@)D6~5%bhB%r#<y7}%eh^T2Pnybw2AFqg*3OD%MIE5H<qiF3LRm!YJSlWh0qP1-S_0D%nJ)42K)I>eAO20To?<7kqrb&l1dfSSkwy`l1D9L?df4EGUrIx6$N5g2IkfEA6TwQ=`~8s;tjE>b8})bgUvqpJ!BEd!Pr%B8&M)y~#o_ZL_;=y;qoiHVl@$={Zg2D^drCs9@Ac=d+>t4VRGnLuAj(1)F4t3HIxNtXkeY<j65!Ee1d#@aKKo&fYPe7es1Qj4@j>c^90MGh=;d)kAan6;P=|3x@dN{&hC>`=fsV%}i*jnUggGEoE`DzIBbX^7}s&RM}(J;K3o-dW=dS;4B{ZBl`1K=n^rHr!TLQ`AxB`=M4iie&!Ug}S3<mKLIua?E-t?|F9VpjucdchacO#rSr?;;rORszbypsc8v^<q!iPryA>lQ_?x_vl8fOSBRhQoWQ)fFt%lHG8#Q$+-1Rjjh+S^hoZWf3ZoEcG%pg)2e!%uByEx!2RdxXad{ehT%eWhEG<pjF3-KpJwrEDJhAkIYVF*E7)fMW^Nh@iOwFtA)xbJuJgD;w#my2O6g|D{+3K4`Kaja$$I11}qL#yjwnb-=q+fTX{plhhiX+h}Z6rYxW*(rg*`zFEgTbi9Y8D1$ZY2*AQ_fJi$@PRi?r$`?UPfUqcDw1CTs4|=PNF%8D^iU*GW0Col!04H*-bsAF0O_rC0eB=u@$E}dYQ^7o!3fABj*WBnNv)fCOw>sGud*uDj8~ImFg<hXqnPzf|wp8&+nop!$ox`C7pJl%zxzlnMG+F9(hp677$^+?l%hDuzrU@?NB)(pYwC)g0gdlpo;Wl-=9bOzOP7DyRDUOCRJNFo|Ob#L#c41Qm#CwKR61kY)%;iMl6bMOypV3e9A9Ln#Re~)f4WXXc=DgU9(hqi;{a1!eIgrz-kxu4cRN9m0PpQge$b~&Z3@01;4Fi)a4Txhj5NMcY3J@4OLb5pwCT{=Bx|FTwXOW=ArBV6~{E_s>}ZeDVpJlcvkTo=Pg`?U&39a|2enaT<lb-XCSHE#vH3y->O#EN|K__l-?oWs^xnbAxq$C6f#9S*j*gasRh8n6zdoRMdk~cvpvg(lN~a-Fg+i~Ncb(vy|5Z<6n>PGX$6{+mFbiw=eDvuL<Ao8(WrUI=pGyKIHYy!>R}GT3NfG~&?J#ityS&HX?YUTm5&ld?ILE7m=Ko-pI6TIL}J0s$&;u~MHK*<eQR}q`3i`gDe`U7NJ0$cq|qKlJeuf#TlJ38rKR#)>sd#NGIpZV%LU^ws+8BB^sAK=a~!i}Pr+?TipZX`LAgiCR7w<6jN=QG@nE)VvsiW7#X^xO7?VM4$62ftDvNg$)pnrRQM;O-66yvcpI{p%3W)NyqDh=yO6shv%gBAGCX7hMBcj8U%cUP3F-xGXY(|wo7=#IquZa2Nw6v+2m)|Sh55?^kU7b0uY?-5IeiTliEP-tZ!9uOF%j0O3>4h*o3<LIIag2(Y{pBpB+36)i)&$CQl_slz1NEpRioFoSt?HR2hrm{%2bb6<SEJG}X#%s%xCzo6`|4Dj^#$fF88wT3!ss?IVEVwym`jgqD$B_ndn#)iTX5-+QgWFC$u#+8|ByghxSiHjMVyT%`{nq-q|56<dC8C|vkn801*NuZ?FNqUP7|D&uSu%aP$4tK-Bgm45>LgNsBs!{R5CJi*2PS>_z0|WgO&It=jr62pe-}M?qeT{Vk)7imTKWcgG|D8YXUb?9VUtfou;XI0RmG&bT5p}m8B@L@J!;Vn7O*CDposp7j+(%m5P~7EjuZd4eWsysY0BRBc|3$5a(CO-tMD!Cz5ESbg7naOp{PqUaAd1U0F8vS&=;{)%uVp^~r*1xBj>0Pl_q`bUHQezPf6kSsG4~?>&I*E?7$2F>%QyLL1F5kHyKma+D&*@Cq3{Z%rxesP|p`DwuH#`FGh#k+MkOZKQDTOejx8jw+OfGM*}fJ2vx8sF&D<UJ>D~Ds@n$Q`fRNdjM9jK?Wnr9Bi#I0xC%|?I1|VhEYjsFy!c&2vl93DtQJ-PGfzHffSiuv0s0pmWJzhZB^QLWbFZaI}B_S6SlOayk)quGJVi#PD!RY12jq-8I#qY(1vKPY_=$mIER;g(F<sqNP5_GGIP>sYa-MEfrY|uP@HAJOWt3UcvHrKm`NBS98j^GXBgNx7=`n(Tpgk($~imwPEK=7OWImA<RHQzY=Q--|I8X-k`I?tWR*f6UQ>nhpkritR&T`bwge9;^DN8E%xPt`pv=P-;jPusJ+iK)$_H$zG*P<TBMi~UFFn4yowamU1J{+R%MVyJTA=Jhp79bBP6;)!M#P_28GRht)5WonwK#=!^;%7I2rUmRW0jWo?W>3;(PBZH^W_x?%}4vi774|Us^+qO#mt9;L^_05bklvwx~T<x5gcT7DJ-^r!IhR4CDH1rvM`7)H?SB*)YFU$lKI4S_=gmhl&N+WD^%F8Zov15Y`cv!P1!gU=WJc!(W!dJa7&35QpaTQD1^DRK|nW;g=u|BCSJ;P*%yoViiUEFo;d~f1l9rsYOP0h9QI7rq?TEEN712`3LtWxldYmUic-hdQCz2zsWU`cv%`^A&1uuBsM7KnIHfUAF2taRilkrFAx3IlQBI0P(W-0ydgtL~1uhdZOx18f1Kr3$kVIth5Kzx24<Tww&pFeOF3;$B%~HRt%6OkjkTa34q7*}5-jGcCdU*NLyy0Q5S4IU^Rs&eFPpJY)Nwx4m%5CVW6^jwcp3#;_DDM&{#0b%q%!}*0sH(iZ$YXu!=we?n)*c-^fhrd(*%kgIj(XL+*|9=-ToI2m&4uunaG&=O^;E7A&Dj~EaKqNwfj>=2eB3|Cac8jz{HoR7>~kr2^|ee_uL^e-s8dQm$r5dM2$kVO7ni8^c8sDSx_lV}sdZJV?Pw6`vP67iIT|g_r$>3z8nty<YgRR*xT$oZzZ|OeB=`;49wry5>vrnDbc(qx4da6fgYnvsQF+xwd%WV$6jh_ZMnM4&T2j;(Bq)kSEQ~`QEV`tQXC^?W6k<uv`Bjl>kqJ9xTEePaZ?S^95+&@A!;^wGdg`x>hjUzKV}Z$<e3xbtC2Q@xPHUufL0PbZu3eAdnW1lISyph;ZAj{E1Q~cyIZ~2syXh~Hx+ra{hI5u`GAryzA;+^<?vA$uU|wqNlc!lVIC0BPni)^6=H^42UCX%UhZjL<kDZH<E&!FpdLs<_Wm_hvT&~5okKp|!=GOW<m+xz(3Y!jp*L8gh7*-T@q4hL_j2NS$s%T|NsA$qatGusWz3oyu7a1N?8BCK;mUA|x_;bB-urCVZ7ONGMyS5(v&Mn0n26!yoSt}WApqE=w`KipDop<Q8L$9mdC)AzDxx<k}swL1>EK|*#+butHg_0mnzNt=1Gltd+OczLwS~R^46)_gwgT2|?KplQyyp)zQnA5g8Tdt*oQ}SVE!i+04!7{^>nh8n*28g+fphQEf)OTdNSV1%Jkr2|{#Nd`{(5$JNj#14M#F@Y}L{Q|kD15+SBR*!1`1h68g+^Y&6Xh;3|FqR`ziAJz`m&)l1xzM9-l7u>`?O9rv8F)47M1ks2$;LI^cOGc&_m`Us6uv9Vcf!zy)@PnxKuoywnX#VBU*ba3g64~W1FG*Xa`6v8*&042^9i5Yauh?;6z=uRZ*u8dBPU~3-7Xmw*bQJXfWwHQcAOQzpZwF!iI?YW3sWQL_=wjLwMU-h2ZKLmZ>YGs^|BXZqVrOII<p9+pN`F;F?juKcErlN<~r1``@bU@LH5UzmGZZ&`DFK!mRKHD?k#G{NJgjE9xyMw|uKu!adasG7b)$mz%s%tySZ-3BOC7Jxy7k8AA)RKpEYnk`@Wm%&fFdR=;N{rlsJV*E&_(J|T&CBA%AYlN^ppfI>@qNQ*5`ppfg2AM+Fv*&}>-nm2-^2I{VHnfI1|yL(iniR~oM9(M{`Js%f1+&vA$Qgh9_^tX>{*tXQFqmP#~k<!%eKFkOe&oP;W4_3qG*f&LJ+BAc8;N+fB8NP^ici{TE-eYnWGPNGlf32wKN&!%-)Orf7rZIdHZA;&d#7w2iCM?vT81!10De)n|VU&Aepv$;)&C?^f?J_@snEywPHg>MUq7O~$+%=|LGzbZdPbq=_q;wY!y#87?%H)aek!%eyu;qrl712kVxf}b+?Q1XpFui<xcl)8Im*J1R!pRK+`uH>$Tzzaa9h}g0N~4HNVDO}kBeMgpi4FdSOcNUp&}V5pa*AC0)^_N3-;n>BeWNaosG4P)KG`;Oxcz<qkNf`xM_OOm')).decode("utf-8")
)
_BRANCH_STEP = 168
_BRANCH_STATE = {
    0: {"last_step": -1, "shops": (), "expert": None},
    1: {"last_step": -1, "shops": (), "expert": None},
}
_CORE_AGENT = agent
__version__ = 'EXP011-rc-route'


def _branch_step(obs):
    explicit = _get(obs, "step")
    if explicit is not None:
        return int(explicit or 0)
    return int(_get(obs, "day", 0) or 0) * 24 + int(_get(obs, "hour", 0) or 0)


def _branch_shops(obs):
    town = _get(obs, "town", {}) or {}
    return tuple(str(value) for value in (_get(town, "unlocked_shops", []) or []))


def _branch_expert(obs):
    seat = _seat(obs)
    step = _branch_step(obs)
    state = _BRANCH_STATE[seat]
    if step == 0 or step < int(state.get("last_step", -1)):
        state = {"last_step": step, "shops": (), "expert": None}
        _BRANCH_STATE[seat] = state
    state["last_step"] = step
    if step <= _BRANCH_STEP:
        state["shops"] = _branch_shops(obs)
    if state.get("expert") is None and step >= _BRANCH_STEP:
        shops = tuple(state.get("shops") or ())
        dominated = (
            len(shops) >= 2
            and shops[0] == "ICE_CREAM_SHOP"
            and shops[1] == "YARN_STORE"
        )
        state["expert"] = (
            "high" if "YARN_STORE" in shops and not dominated else "low"
        )
    return str(state.get("expert") or "low")


def agent(obs, configuration=None):
    del configuration
    global _ACTIONS
    expert = _branch_expert(obs)
    _ACTIONS = _HIGH_ROUTE if expert == "high" else _LOW_ROUTE
    return _CORE_AGENT(obs)


# --- 部署入口(兼容 Kaggle 提交环境)---
_CORE_AGENT2 = agent

def kaggriculture_agent(obs):
    return _CORE_AGENT2(obs)

agent = kaggriculture_agent
