"""Kaggriculture 农耕策略智能体(EXP012:Efe 固定计划)。

基于确定性动作表(route)驱动的逐帧决策,附带多组运行时守卫:
除草修复、饲料应急、仓储空间管理、高端产品抢先卖出、
对手形态识别(羊群流/奶牛流)与针对性反制、终局清算。
"""
import base64
import copy
import json
import math
import zlib


_ACTIONS = json.loads(zlib.decompress(base64.b85decode('c%1EB!H!%<a{Lv6=RIgfBqjMqk+UYTBMmVmO{@h%5a2Zo80&-Vo8f;q$)4`_s$OJ9L{`0-CYC2Qd%F8oW@S}nMn-1+`oE9<{r5lq{<l9K{nIzUK6?G^&6`Ib{`AeG|M>mC{_Vd%z4hrofB*fD|NPtkeE#46{pp+L3qQSkb^YSEk6(NH?)EDC=C6-lzB+tDfA!P5zy9{@msdYOyMFZXx1Qg;|M<@(_{*D@S68o_zrDG-dhzKm?_XX$d;9Ul_nW``e06>E%f}ZN%a>l?-n@AC{O$UCPd{uVe*NnCU*5f5KlY*#``1VBuim^p2=L3z?c0}!m&=>|t6ooUuCA}wWB6`6hSTq^ABzXp3}W?iGjVu0&V)ygS_XEQ!f06J$*-@UJ-@Q`e)`t>*;V0>PiWMRhV}XFUsk5nDdIS{MO9oq+m2&pR?psE-6BOC26V7|ILO`<gH>_4wa7O&?|?;uM=rzs^QV>A5BTmSGX<!~MjKEE&z~Kq+g3T6`b8Er+b5M^MQD%3D;?=|5g4zx^#{^v-;CinQGtHrolT$6<HQ7;Nu%iPa%MYfV8$2f#wx6w%_xJvR;+BZI-rIN6APtXe)zb{u!StH+0Ab-9WT#EBCbAox6+tyk3SM9cl9`=TkRoR2a0Y4@V&dAIld}9m247gm5x6w`L$W%2tWIe^nlF?_+9fjdrP-BrrA%}9s&OD_26ULI%ebxz;Bv8rsp@;*H_Qq{`Tjq+qbW-U;S&p2~Jn@-~(+_8+_h9%-P9nSq(8?u}c`Z`AX=|JjsGp>?nVMOUyQptqvZiidWDH%|}M@s2zA9*BCk4>o5l_h+axPw1ZwEUUQM8n(u^kNTh02z~!z79-B99GYviY-l-o`6MiZEGBh<hX5{@3LkF1@`r2WUYZ6XPT9sQIqGC7b=iCu9gB0;e>33HVk6|=g#I}y6fcLCzH3&e<y>e~D{_jfOehRuiV7T)2XCLloO|J&JlaD{-Zq8iSC-aBU@zJM#j@bQ@#QC@j-`)gJ-Xy<C-?^)PlJJokenIpYnw=@T4(tqf9UpYktbdpsX3_>ulsE)LyZ#n+>NLBA{uQ2ufwMZ_1(a7~%38Y|<=Kb%z1{_gUrHNy{)`DH1N54{Fm&_l1HL}s>jO+=bE1=XbhIEPruV`mvdjWfmO!%Tn7|_e?jVV)=evXGfwHStI_UEw*hB2<M{=&yDO8s&vbc-)viwM-yO+;y|7EH_1AYukI1rLRV_Q9?6>5h1RxcOQ4|-xjW!SbBqR+-J98_6gd#1u5feTR)AW2Hq7nG%$UZ}F>6NjO&gK)!lflP!o8z$$dtx0obpBHJY-{wr`T|Myu!SLLCi?0v(M|c47zuK>FxyL^oHag^1KKXF;12InLxS2=)?akZUXYYTyy1o4?P8HRmMomy>EOG|ONKbCZH8CH%IqWNky5mkxO2>MR>lV&rM~9qnbG@$uZ*~SHAka&XSCVJ2tSnZ{fMp@Y*c1YXM||)!R?EDzpH(pFTM*S$-GmnBaCtR_Rf2vv)YD;P<SERVh78}s(E5#0=M%s~H4<aJLQY4kSdRjpgNVu-3+n;pAtzxjkN1r8onL<zZB9>{hxCgkaomR8Gf<YM=76;H?|70IpM*ovv&BcNpN0XjgwFH#H#gS@@HKKJj~_Tr=f{od1<2#)M?xg6^S->N_l9>e0RS-*{?TOi*jDZF5pVhXr&*j~;sc4{9UT|Jk>7YU<S`@&+lR2IrV@I8s-QCH6~~?h`a?m3)CQ(74&k&*n!;#bQnXc74v}E>>syq*BE#xe7L@=ju}*SK!?v-XM&U!X&^qT)4uBfCz!Q1XVCdajLoz(954bo3et(5pCOLrB`adsZMsezR(*urK;l#2*fn=_t*O~$Qd%;hXsewV?g4HntiGi*k7!;$A=Ss2eU=goM+Dn3wfl>x;f7>N}*~`U)jTzpp;GyBJ4LJrsr3U~^Rbo$N#3|OnJY(_h2OVckG~)5rCj_mpWjZuFke5APPQ-&`#WLQ`lLN4ff4Y1!<*5wKLxa_V-3>N4KyPZUH)5|w@d(7H(a7UhW9wx90id~A96A<$<c?s$Im~@d+)(5Go=-}*COjWHIzaxN9<N)&KF=qxbI_^kLB=xt>bxJn0&q*A*)+QD#kOiH%bguf<mXq{f7yhVQSgb6yy&xpk+FL6)L8T4+fWfAU06O%JjR0l>0V_)Gzx8R?JDY_Q<bo6dRc_z8;t@$G>b3FBPNk`9ZrC~df*KBoT2asij{<5?TMtL#qsA{=~bi>*Js%x$29>1%`KQUK)KNtI3+HILxgdk0}?P9gTPT)%@Eo~K_a0!^Dq{f&oGD+Y@bmU7JKz1CJw^Ea^WJ3l&MlVWsJpja0bee+oCjh)Ixc9uBw`k%X5nYMGA=ngHu#-Q5Z1UD45Mz^e@EJ2XzDT*z*bkq)D=Q5S63x&&WbT#K*Fb{8imL@{}D))WweyjRbvolj0m2HW^rse4r1y+n72$K}Tq`ke&!%6|&p;*ztCe54Q+%)oZ2*7gl;K|Df3V6$`%?0Fl3{>|JLwx``?7zMg_5z6X2ZkR0{8RZkFmlMhRx@7C4_#c<F;b0QI)#V(8*7LcHHVVK9xeNb)KP(!^eK|}(0wLwIJIIZoIXOK3hO6>+N98*&-m*`Ih;Qx)ocKn2B$fJ)xM25O{9tnX$vFT`9Ni5jMdC}&x5@!;?iZq4e&YbW8{k}AZPh~7`lnfTaEro!c67aCjoJF7oOe%{wQ7l$wdGbDKSQ|W-VagthhR*^b`apkx+@|R62F;%AeuOtshD-<wLTp{E#0=*M4SSAB<>3g5j<Eb!+pjPiBwY)}Rt1s)d#ZULrN3Fu?88Wp1gpCTFQiW$`rQW^CuH(4jA45e+~bH<a?4c41s|uATR2k@Odbs$Q*gQ2124V&XTOk@_k|2|@lehfESkow`CbcZcBIS<B0Olc%*k{ho+2({;88)(Dvs@tJop?sNabz`gH+Bws@6H9GYOgjXLfi5CzAOt04%wU;IP3cCJ4KTjYmm584M#K>%&%Q@^;ju7pZ{`2WTY>;F`~ZFOpFc-V){a<Z1azH=h8r|1mpie$YHg+6<HL*^xm-oi1zD?v3O?IKpH|i3Z_h;nb#XTfy)z+8${MjIUB&phT&>MDlTI#J&V%L?n-bt7(GCcGgxP)Y8EY@ut58A{$#Et_^2Y6>pX&&nVd|;rhWTixUsFy<{EhBsTX*zW!&&#Kv^RV5ejxDsl~hry0w}+kCfnz5RvCh;6ZBC;}k`5*2~ePxt%8=8vDge4N+>SkpQ2j0r$#aFHD$ZDn0+TCv@Z7&OfUT`w|GjaAcY<b~oB6pzZ(<(%3_vJ85rW>&v>2neT~M8cX6mrZY8;-)Ij8O-0Wz<7||AnjQ;t)HXcN%C36IXnKg-D$5gKpW^XObr!n73osJG1?Sh<t;)Eoy0zGdJ~(10M}XMRUO965x4ur+2mwy*exeJNo;Zwlg`ZQu0UU%sls_Z{NSvYo1wj#Awtrrt{<KyIuj8~C8D@0FIM82PeJj6uLIRqONc78JwYCA=sBT)VOE6bA+=^uzUYy3d~AoCDMjMQ-&1F}u*8sgVOKr}b{K!h+~m+o5CZqibry*J1lEYZH=d~gA*9m?h5g;=;37Mmxj6;x1;KU%|D1LwoMceT5E$}By#B<FFj<Oxk;p=5$IBd81#lSS$a4g#iii}*kJ0IN>BUmfaI+kfd?p+`25E)BiNb(tu3Waur8q-q1=>8Zws73qwA)RUt$-QX*vzm;s;b8mCxWk)*<gFEp<(*cvnCzA;Pq!YhM5>0(}}MLwzVNZ(>yqwIhj0Z(pF7RN652divS@~w)%4<?EYS{VOEi^HN-Wo3)4QR)$)FqHP60;^Jlx_SP;=70XKPbLd^lL{WED}4ir^j*6{K^s3$Yegu*fZrpKH!SStXXRi&7tYecX-6oY2OrKQ-?*cHQSgVr@mC#N=<mjqjW|Bo7pi8RTgDoyGaL(K+<z!RGzVeux@I>c~;sbj$q{h@<k#a1?khOCx#MzhCII7pB&>Ycu5Umxg=NdqH2h@EvDrH<2#I7PcK*+NSs;r>K<NXRC>(fbZjF0l$mzLl9IBxB#G8zfEP*r^+U*O~+BVdrxQR*>sOotP@2Bvn<OvpyKE%u$ad%$9~6b2|#y+wjOIh~qM$rosapOH)Tpz%&OKWB7lC<E)N&*f_*BJJmR3hL6eSS>CJ;w+e6E^{QwYuqx((S<>f#gsjukXGGvZ8OWekA;oeSJ3fJQ=7J(tW#4eOUYDJdR&0oaGutKkFo|k0yrhm#hE-lyzpitxjd9nqK(^`^$5=I$-Ri1Sy3<Un=t+PQWJ0eIjD_6r1P|+sKQ2jPlOqtYnb-FY(Aya1<&tlhK{4cmA~jR#G(i-rSDV()0^bH8KEzd@(ZdRJO{xxQJ%-Oq+I6nk7R{7Ct2-?OUN8*`zywJfbCDoJhD-n#)<n#~F7)U~8)aN(9r#K+Wz;KU_wGYZ|4_^QcP|nA7#dL+i)q-Bv3pSS0+mQyU`ZN~`neB=L0)AQo8A3L0Re419SQm4OBs1jOF3t|QTZswsK=0;ySuA8DCfuKP0#@vH@`jyC}$$6rB{_J&j`2!J)reMh{Pnv-2R*vH&&2A83{ufzSWA1w!l<!B1Xa{C{Je{4bl+^GSnOhfl4C%lNuKFp)6xllwZbe2-<;HB?%U%a4lecWF&w4d|Ikh?z97%SIbpGC1wz^nSuf8Hy5%%bkCk*D9}4Sr~kutk_&rCz%+5t1=3T-<o_|;iqtNt9qV`>9x_1<iLaR<93*K|gt=jQPQjcoRa<aa3^b7$I1Zl<fV|OVdjXlpD1KQ3+NUWds*=<2dL>t_X%k=`>cj>#IF8~-yEC*U!s3pTnRxaj1p)32>EuHO$$)J$hnY`S6;oS28rrm8E;O@tqOI*qs7GIH@R_3)OHbelLaNcr+8Q9;fTfuNMLZ7ee7IQ%%FtOprc+mt<!Z_LbxJbwSHgstF2dA04Vd>Gs*0h_T_;iy)S?Y!Z2e{3cU_RYDI%eT<tnw~P~Cz&E|^h<gFPwe+jLqZqR&WDqCdkA)^4QJf+A8Bg6qUcKNqRbk+5kNRuIjWTam6sPlCTkM9}L=NGQllVOV%8SxcVS4q|#5rIGT2{EF#<kr0LhuGWwP-lT|Y$Ql>}KPs=x_)Xa<U&hv{LDZNy6k9A0ST1TYqSIgsQbgcGaJn)eRE-|pK(T#A8Z0I7h9p<gyA!o2C5Qq86bbe~cuO0D8I^FLqpaK$wonp6mV_#Gy<4tor3`Y=%B^;oMRjT7eVooy-hfw}`}<m+`4GwWLMR&elX@4CIg<_e9dNRSiglzf?;+ico6Ro{C{qf^H63-MR`{O}(=!0%_ATtW_i~=T+wf*FwNl)7@eZl>C4-ZRATfzlz*TBhFJ$PWMLAX}K{<6$n0>43gb<JK$Q$Wkf`GLo<&pZmU=P*^gA9~wLegQE$s{QL=9e^$O|ncD!SIOymg*_y8Q@{kk|TW6a&redzA`2Y%Qlx!8Vk9Lsy!5*(^lBR(F0d4S{tW9-SI>ZNv<>%IMU<BV5m^Kj!tiqCY|s>@*t6}Y!reF<=nJ7vUqGM5Qff>>c#1b>jMW%0_$4$1Js-($9wY75+kyp%4&UoOZbbD2+Iv5Gw<7>_98)jg97-o!wQc($4UVtMH%YIlaE0q0ERT$>AWe{rG#Mp;V=!$o=VhdaDk*3$QRZ11IGgo+3l1kk0=Z0hs3C+v2Y-Sz#1PosdSfkQ-c?(Z@c7NC4S$(^+&D1C;M=nk`rtnpfSaeNeV2LeDhAC14*D6*E2KHfkZ_~zK$Y>@(f=1xCv)Kfm)cRmeDJ3LRu<K?gi|W)s|P5Z*d7JGGxOghN0Kvi1t0u!-NuNtahYO@J@F@?L#1(xIPhDM2c6a5{NhK7%8~CR<%6FtSJd3aJ9ya4Kn(W7W>#IC?0Vv)>%8?u*;z;V^h~kCgShAQ={(s(8?HbC!Qx(j>JfIdhiORVMss*T5jZ3C75AmD7Fpt%}dTg5+{MEUcCC}SSMAxgT+|X^+_@>@#GL3tGr=<`o;*`qt-+<oW(4mftK<PVzRceIvvT_J<>_9o>-(-5OzxmC}H`HJvhfQsWHjEQZTyhu2RUIYmm6uq>ynwbc>i{*~kI0gE-&CMe{ch*q#H>msX>l<wZvnU&1M}#KmBO%qX{;gerNF9(Sz+Yz2iqygF}A=@#(?1Al6)ASaI;tb39td_tBg`iQg}+L#KmYpWDb#>(1H)UrKd+ZDYf14D_tsMpF{X-6-+448*VBuN{^UXD)(;;GVo%*d1?j-~W|5rzOE6oK%lw_Lv0jBb~XU>D*=E3m4Wnp&iKVG-34unT}p$i~Mu3bM_0;bBJX&}0z}j|BrNSR${ZS~v@4CI^e>RYy@M&779c3hwe3>Qye7pO({62IgvO5{{6D?}%2}BEbpBI=yh}EYnGYUn|Yzfx!4ZoL({UO4w%!iLVnQH;AcaMA)9~OStfap5{B|QL)Ot6q<CcxmestCW*`|NqdotA*{*tZ>|7~G)AuVLb&|S2y6Bhx*y~SL{qDR!Dys#@v8N11m@d(XJnZ^cErznJi{efXkDEv!WVgpaB>%I`07ZiXwkoK6&=*4xPRC*WV8L@7T@HznH>gs4#4IrjdqsTmI-mS?gQ?OV+!rG@_r+3C1P0P*^8)i!^pv{P#BfY7(-pW2tH)mS|r_2Z?SsqD2Mz;XmjZJ6E8zXg?=6e!!b-sKIv?4MC>j`IRq~LO~tHMDol8@&|FUwj7@&x7hZ_qw^ifI=GduxnHaJ@f$Fij!YpDjnoBX%%vl28XVVN4zUUZOxn@CyLByaE02l1rgX3mkiZ9eD&TTw6@ToPkK3y4fI<mw8XqekD;TJGkx6le~^8`n}Swwf(8lLcI!3WjOJ_CmPoxC^E(q3f7QLng|92wEM@N93enF)KA=(+~DL__cITcYUI&2XXg>!>pCX&-B`>M^gH=It2ru8jGz(PX|fCpe&1<O9N6So(^6WqeB(S=r1l<kt`6Q=E~3M#KYNbW}i34KjU2`#JA4e?UNp#>mMC`Gb%dsJ1oO=g={ymhUjZH|;jFV=MHyHwmyQ@-yVbhF*|Een@-HfJI!Y76DTP4DeU+avChn^`2uxK-YYX@nkRCs}Y;wUAA~di$CL;IUkgHwHVHkD+?oAvL$EryG)EaQ+BcPC<>(zq=hiKP^+BxjbaXK)LdA(&XdR`v##?B;Pw1*7PG|~ozyZd=dn6{2$84aAi&TME%)|=D+hZNNlfeIFGAwoNYg(fQ9yitVa=E=+tmJmNC<~)7i}J7c@>reCS$<yb!HQeF+WyVAU44N%fllm6O4r8M4oQ&xuxjk#*vmO3(DPRDx}d6KO>TKpJw~fhtAuW)@#&h6ePgEnyry}2!hS#>ZGh1II>sa@D3-D(_n2siRFe^MhWh#5xpSC?3Qrn(`Utq*y@+a2@sTgEOuF-b>HPq|18-@LI{RAOL#yeR97bR`O(E79^0sL`AfdGG!TT%S{$pZcT}KJ%DpE!Ldp2rI&3AQb8s42GEWw-K*o0PWt;%9usJx*1Z_2F^*K5RkN48DouG+H<W4LTxu~Ov$+=Qbyw#!s*e=_Fr0Kbf^SMlx!)_X0Wsco1QIB$3<N$rhJ7T%3;&7To{Hv9wP<t-n7D|ig_%obMP>9XZE>5D{A^xU-8%nBl!%P)Hi8QX@of5N>3l(jg?FOR<qom)z(Jdk_A{E?Mow_QWV7O5u@Y6`Gx{&qf*fI%CjJVtkE)q)s<U<`Cs$rQ~<QVU3WiH|nvlOPLgz|3-6GrfRk)kJ8e&##6-tgH04`PhXYX}!gIn&MwE1og32+~rkKZmpcnc|f1@UR6Xhv9<V5SN=hC1&90qGb~&z3Z#y;ja)DqSBrkFp+7l4Vh()<U>+rQ&}vzO6Z!xj;G#J5MeZl8Nka_5rV_W<W6SChC3ufkUbw5>gJ6n;PiS)mIUI8#KV<CElbB-<Crx_JanF6LG4c!E}a9js!f;(02%M!37Qs8_33LLm-X!pL1TLhc<_0b(`E^->V4hZ+am_xQTQVscc=Yzd6@!Gs@I(3`OI0r_>MK2m)Qlj7SDfz+@ql{?I%!#czT7pR18ZU20DfbAU1>36b$0faE)X=U)-aPF-Nueo=YBW@#}As5hjuRIe^#@@7<wAfj3zwcFTGxT$bMFeGb;PpWXN@sz{325SE|cQ7sgJN-4*7_+~_rznWCO@9=LYT@%gvUwAPR*)|<ac!Dum@TP@%P3ajconN`#u~sK!YBC3=U+mM|Q+SL9OUYz+dkpC^cN=?qf=w_sp}wOL*D9$p$(IqF94tY7ZlIVt{WIUFh13iJ26Z~7?&i6-MG&w;;4lj<!FgXl3C0jPQ9@@1fYmkFFsYc98b@d{EhI&4qa%}uHO&^jR20v?$s|pDcd%ukJy2=6k>`jQ;q(+{Ru)_`k*JYdz9~|oGJQLqU&1&xD&pG+&V@{s1DNpjSY{+X>&oeZK;+}>55q=zGAT6td<n!1gS=wK1PR9baz<f5^-d793!GLtGA_gVqlAH@18{x;a2R6B6eSKpXJJ1mua6nL&m2}IP8~$l*$GJw3!PnZ?A%0qX^v6B$<kp}YJ4>@k5miZ#^7}nn;LxxQ1nNsRp|0PtwLr_W7gJ7I$lS0n6xv%Hmd|(C@hq93Xba&dYvLNPUyXt>*m`iOy(cS%LXE_L;Y7d>2#3pTZ0OSgt;-%^LU`re-e{-dZm4^SOz3zd~}Xddk~^}Lu$_F#Yc$1*~JW@%lO>N!36LtV>MW+$-C2E?F*1#l=TUh`=aWhBoj5-tjcU{c}C&s&$+re(blNNbMC7W5F^oB%-M%JE<|}~#XLNtrwmlZ7X&8oNHmS{ha?@yw7WcmO@g@?0HOAt>;#g4Aqi<VB<LZ2Y(bYq)vJ8dgv#2()_Bpp8kX(SU6I8ntyg5Wc-1q(LaW;h^;%O81*-Bedy>kMD^JE+_64{GV;ZJ_AkJf@@cYodXV?Z>M2u+({!H+{xK9v)+CHmwY~Prs3<XS<nX5!$F@QUEUi8Y?gS48I{f9OM4@gApB$%S(IbBSsw1-;=WhLiUki*bAI_VVlOi+bRW93;V78T&%#Rtw0>yK5mfqreLg#`fwc@t*(;c<sb)M?cf5p8$Ex7&>I5#K&c!8rijDWL21g6)KyBI5|K&9bHfmL0n|qkUolkgXxO1a}~yR4YcIKgA6AmxG&x5lf^%o)KoT1`G;;BTTlW`qf}&5i%s@S@(a1`ST1UB4Z}a7?GmUO{!8iF3AG><*O6Wa+qzU#~5)TmEaP)u1-cJXc??1=2X*ipgm~?;J&ZOr^vA&&-yjW5b!s1q$`B&JO-c={S7P*i|my1>>-RJ5Nov-Aqx5z&7s8YsYA8Y*A<%N<|JQcoKKut%*{65{46dsDW=xMN_oYIj!L#gngNlL@(eT>ujhU&Ld}Y!#gISVlE8=4rQBCCwQ71OCmF_*NtzTyj%qPKrbnlY5l4vObZ5~DX2ygvHX>xx^lqty<_|tSScp=~@dW`F02B4(Ej4h~x#b6CiW8uzQH9)Z3IK==upy@^WJq_VNP=*)5Y+S^9K(k_29#qc@)GHRjP{FtIMD*`2m%^HlZCKIz-Hv;AMfiM|L*=)$_!)@l2PSeNvD~^xtojgVen=(|7qnt)Y`qWb%ne=vwPVMTUP__)OZ(H<x!HyjL;PY01lB?iL8V1OW<e<MQfm^eC_*CABB5q!Vns%$0R}+mvbwY+%i~JjN?1tjdgPQEW6PMdIdtZp}^@a#zDE+d#wW|(fEx%v~4q)X!8<*8F+0PrEHV(OF0V@&E!zGNgqntP5?4tm-;1%ii?9EyHiWJ=n`6{XerLeXcIfsHQ7k_@Lm(F5O6$X%O_EcQK*BHFF>|@k=1K6DF+_#G$Fl!F!KpWdcr&)QP(g`ybjZD_v$(%<q~qK?h0iH-U~UvtWGo1%1{&NDDQ_>qeqyMc44z)0d^kpH5{i!KsFBsrn~?~VC&{FT!L&xnrYcct!9b_0;T6QKgiJ6L}Z2a4sg*b(mny3lYuA<v9qhW<WJUmnFO9$-q*z<2tq@lg;!WvG#^*Xie^ioF-4cK4R#InHUWxi2f9G!)`FcazCLoArkg2<Lvun9Da~=4;qGxv_Vc`guI=N&nCiT16Fe@)w}3nv-Rlas&eB>iq#fuTT5Unn=hH8D<?~ql+WYR73)?=lHUinS?MGlG0sX9O&sE?Wl86z5GVC>!(u{{1Fyys@If>ZCWSwifY$9$>ixRLK;2yAkMTDbJHx3cJ&fcHcHkU}1)9(mr7+W;@P7<&53wDp*wmE&+;yz<IX?_D}T5g2^I;9vOBh(Eo0XE&ju182V9Jw;LNQbCK*ij`Ch+8xz%x|DA4CM2uX#0_Z!U;DHYtc-mP%@L2U`cO=8R)VL_fMf8gGjn#VkIuK6{$m(k(AKJCrQY=lL&^y6a&s2iwN;q#k&aPZ1Mn_G^>!|ZY$7CsU%qUG8E9zf<|m9V22Qli?^nWz{XmU_2ov+T^czOXBJjcLqk^c38g%WRqm0SH%RRS&U?6tP<{gbd{I(i+SU4cwG|EN#FJ;o$Z4MDI!C}<vb|ucE}nWF<E|Bc@5RNXyD@99wN@Ow9BZ?&lij+@%nxZ{BG{LV<FwqO{_3B%`Y!^y%h4)18~1pI$oJM2mJvvT@u@hM)A&^>$T1Nj649G?w7A9cBEetvLj&hI$GNO}a`&>7dqcgVF0R0!thTL5^)neSsZ@g`DaIyHg8y`SqP<JX4uNt!nV|_9(rL3|=_GZ4VHrf3+7>Ate}Ex_(atuDK@F8l18iQ65PX(k;UdB&@<^R?jir-GW8{H>=YcaR1?0H5g(j-7ntH&b{R5R5pqNZyxhvI(46n&&<-}`hcNVLzU#BvV?d!O2PX=)^?iT0x7?tLf1~|JHDLJ26WGCQM(MMFo#--^&2L|zLbaFYgdpcF+r3ZI0f;d=vi^^Y|wZp4uAjU=TN^GuB7pwk5dDg$BFDF2Xhq*7kg92S7{oXGjQhXYX4I?*QvGSN0GbvS<ITJ+wQX|QMLUvX>K)Ikoz5DQ#`_<@9N6XVbj5cJraitxH_pTuCxROWoF{yA5I{jXDr9^1MIYER6(q9P=Ly^Jc%kF!{-G8OHk}8zlj9^%Sk592X;z?8pJN<|QTtaM<q!vRuMZ)O&lXykQ6bz(ClO(MmC4*L52GHnGz!5E`PGBbJE^ms9@Op4o#K&k6nzGSJ1c5eI4$6APpe=@s4F)3)z8ScHbpADV6H*<+fwWXewk4~WJysq^c`%2M`B8OZ4oQ?y1hiTTT<=L6unGuMNKDDtR)|idB)O2SO7huCq%L-4V=5I{+g!NHcu4|ZXvrCkN$E8wlKQ~F1BZ()lUmW39wfR%R|#{WqV(-vPpk>PE7XU+JY@wto!-mGz`u2PHGixvJQP0oEXJxlHPN*?R4pv5XwZ8_Mn#mh&nq&ft((NG;AtD$^EPuGYQL`T+CTw!DTc8SJJ?#CgB5drM!89}k{s`zN$(yqyKoc|G#(59=W`TKGCJ>czdzE+jG)TnXd`_TA}Hv)I6mJbE3u{~4>WV<zhbSF31XpRL-84L+<69mjWkNf7&Q=!ZZa?uY9e~$H2C<jGc=$dgEKKOn;C-$7Gpk&_fv<k{07{tpkugBLybFGIr)8gz>C|P*PaG~j0L=m>#5x}F<Tm;>Nal@g&l>)Ls(P-4_RbAWB}VlPMfSr6q$hR$A<<%Ahf|uX;5OKNi+szX1Ni@dDX(>cUA!+ZA#->%nGeO^{<Cl(ux$qgHu2W7Alfq&v@v={{t~I3*Z')).decode('utf-8'))
__version__ = 'EXP012'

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
__version__ = 'EXP010-route'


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
