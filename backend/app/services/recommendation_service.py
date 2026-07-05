from ..models import RecommendationItem
from .market_service import scan_bist

async def quantitative_recommendations(limit:int=20)->list[RecommendationItem]:
    ranked=[]
    for company in await scan_bist():
        if not company.revenue or company.revenue<=0 or company.net_income is None: continue
        score=0; reasons=[]; risks=[]; margin=company.net_income/company.revenue*100
        if company.net_income>0: score+=10; reasons.append(f"Net kâr pozitif: {company.net_income/1e9:.1f} milyar TL")
        else: risks.append("Şirket son dönemde net zarar açıkladı")
        if margin>=20: score+=20; reasons.append(f"Net kâr marjı güçlü: %{margin:.1f}")
        elif margin>=10: score+=14; reasons.append(f"Net kâr marjı olumlu: %{margin:.1f}")
        elif margin>0: score+=6
        if company.roe is not None and 15<=company.roe<=60: score+=15; reasons.append(f"Özkaynak kârlılığı yüksek: %{company.roe:.1f}")
        elif company.roe is not None and company.roe<5: risks.append(f"Özkaynak kârlılığı düşük: %{company.roe:.1f}")
        if company.pe_ratio and 0<company.pe_ratio<=15: score+=15; reasons.append(f"F/K makul bölgede: {company.pe_ratio:.1f}")
        elif company.pe_ratio and company.pe_ratio<=25: score+=8
        elif company.pe_ratio and company.pe_ratio>40: risks.append(f"F/K yüksek: {company.pe_ratio:.1f}")
        if company.pb_ratio and 0<company.pb_ratio<=2: score+=10; reasons.append(f"PD/DD düşük: {company.pb_ratio:.2f}")
        elif company.pb_ratio and company.pb_ratio<=4: score+=5
        elif company.pb_ratio and company.pb_ratio>8: risks.append(f"PD/DD yüksek: {company.pb_ratio:.2f}")
        if company.debt_to_equity is not None and company.debt_to_equity<=100: score+=15; reasons.append(f"Borç/özkaynak kontrollü: {company.debt_to_equity:.1f}")
        elif company.debt_to_equity is not None and company.debt_to_equity>250: risks.append(f"Borçluluk yüksek: {company.debt_to_equity:.1f}")
        if company.volume*company.price>=100_000_000: score+=10; reasons.append("Günlük işlem likiditesi yüksek")
        if -3<=company.change_percent<=5: score+=5
        score=min(100,score); classification="Güçlü aday" if score>=70 else "İncelemeye değer" if score>=55 else "Temkinli"
        ranked.append(RecommendationItem(company=company,score=score,classification=classification,reasons=reasons[:5],risks=risks[:3],metrics={"net_margin":round(margin,2),"roe":company.roe,"pe":company.pe_ratio,"pb":company.pb_ratio,"debt_to_equity":company.debt_to_equity}))
    return sorted(ranked,key=lambda item:item.score,reverse=True)[:limit]
