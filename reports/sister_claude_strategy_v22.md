# Strateška procjena (bez izmjena fajlova)

## Ključni nalaz prije svega
Danas je 30.12.2026, a NLnet je 3.1.2027. To je **4 dana**. Svi rokovi u dokumentima su označeni kao "planned, verify before submission", pa ih prvo provjeri na izvornim stranicama.

Vidim i nekoliko nekonzistentnosti u samim dokumentima. One su veći rizik od bilo kojeg tehničkog nedostatka:
- Tehnički izvještaj kaže "latest tag v1.9.1". SCITT mail upućuje na tag v2.1, a izvještaj je naslovljen v2.1.1.
- Izvještaj navodi 40/40 testova, ali stress_v3 (v2.0) izvještaj dodaje nove splitove. Provjeri da broj odgovara stvarnom stanju.
- Kod LUMI projekta piše `project_465003886` na jednom mjestu, a `465003886` na drugom. To je sitnica, ali recenzenti to primijete.
- Stress_v3 je generisao i auditirao sam sistem ("sister claude/codex"), a glavni agent je popravio odluke prije zamrzavanja. To nije neovisna validacija i tako se mora i zvati.
- SCITT mail je u fajlu nazvanom `..._sent_v21.md`. Potvrdi da je zaista poslan i da imaš odgovor ili barem njegov izostanak. Ne citiraj ga kao reviziju dok nema odgovora.

## (1) Poslati CoE/HUDERIA pilot notu odmah?
**Ne. Nije pametno, a nije ni potrebno.**

**Zašto ne:**
- HUDERIA procjena bez ijednog stakeholdera je samoocjena. Sam dokument to priznaje ("no stakeholder engagement", "no appeal workflow"). Za tijelo kao što je CoE (CAI) to je slab ulaz. Može djelovati kao pokušaj da se tehnički pilot predstavi kao ljudskopravna procjena.
- Rizik za reputaciju je asimetričan. Loš prvi utisak kod CoE-a teško se ispravlja. Odgoda od nekoliko sedmica ne košta ništa.
- Dokaz je jak za integritet zapisa i slab za sadržaj. Nema neovisne reprodukcije, a stress je 89/100 uz 5 oracle grešaka koje su tvoje, ne modelove.

**Šta prvo popraviti:**
1. Jedna neovisna reprodukcija (`external_human_reproduction.md`).
2. Bar 3 do 5 stvarnih razgovora s BHS govornicima i domenskim stručnjacima. Zabilježi i neslaganja.
3. Nacrt procedure za žalbe/ispravke (već opisan, dovoljno ga je formalizirati).
4. Odgovor na SCITT mail, koji pokazuje da je tehnički dio pregledan izvana.

**Kome i kako:**
- Ne šalji "nacrt koji čeka ocjenu". Šalji kratku (1 stranica) napomenu kao **worked example** s tri konkretna pitanja.
- Primaoci po prioritetu: (a) nacionalna kontakt tačka ili akademska grupa koja radi na HUDERIA (npr. Alan Turing Institute, koji je autor metodologije), (b) CAI sekretarijat kroz javni kontakt, (c) regionalne organizacije za digitalna prava (npr. u BiH ili Hrvatskoj).
- Okvir je "primjer metodologije i tražimo kritiku", ne "evo našeg pilota".

## (2) Koji grant prvi?
**Preporuka: LF SCITT cross-verification (4–15.1.2027), pa NLnet kao drugi, ako stigne.**

| Rok | Procjena |
|---|---|
| **NLnet 3.1.2027** | Tehnički najbolje uklopljen (open source, standardi, NGI/Commons). Ali 4 dana je premalo za kvalitetnu prijavu s budžetom i obrazloženjem. Prijava na brzinu je bolja od ništa samo ako već imaš tekst. Grant pack v21 je jednostranica, ne prijava. Provjeri postoji li sljedeći NLnet poziv (tipično svaka 2 mjeseca) i ne žuri. |
| **LF SCITT 4–15.1** | **Najbolji prvi.** Rad već postoji (32 registracije, verifier 32/32), prijava je mala i usko usmjerena na ono što stvarno imaš. Ima 2 sedmice i možeš dobiti stvarni odgovor na mail u međuvremenu. Provjeri da je to uopće grant, a ne samo poziv na interop događaj. |
| **Horizon Bridging 16.2** | Treba konzorcij/partnere i pravni entitet. Nerealno solo, a bez partnera nema šanse. |
| **CL4 18.3** | Isti problem: konzorcij, TRL argument i budžet. Cilj za kasnije, uz partnera iz regije. |

**Šta treba za prijavu (priprema odmah):**
- **Podaci vlasnika:** pravni oblik (fizičko lice ili organizacija), država, IBAN/porezni status. Repo je na ličnom GitHub računu `renatoschust-dot`, a dataset pod `BH-Language-AI`. Razjasni ko je podnosilac i ko je vlasnik IP-a.
- **Budžet:** konkretan, po work packageima (sati × satnica + infrastruktura), tipično 15–50k EUR za NLnet Commons Fund. Troškove LUMI-ja navedi stvarno (kvota projekta, ne tržišna cijena), i navedi da li je LUMI pristup dozvoljen za ovu svrhu.
- **Partneri:** bar jedan neovisni recenzent/reproducent i jedan BHS jezički partner (univerzitet ili NVO). Pisma podrške vrijede više od tvrdnji.
- **Milestones:** mjerljivi (npr. 150 zamrznutih zadataka, 2 neovisne reprodukcije, test vektori objavljeni u SCITT repou).

**Šta NE tvrditi:**
- Nikakvu certifikaciju, usklađenost s EU AI Act ili HUDERIA procjenu.
- "SCITT conformant" ni "interoperabilno". Imaš samo jedan referentni verifier i jedan open-policy TS.
- Da receipt dokazuje identitet izdavatelja (open policy to ne dokazuje).
- "Neovisna validacija" za stress_v3 ili za SCITT, dok nema odgovora.
- Generalizaciju iz 8 held-out + 100 stress zadataka. Nije statistički osnažen benchmark.
- Da je HSM/closed-policy "u toku". Piši samo "future work".

## (3) Top 5 poboljšanja prije slanja bilo kojeg granta
1. **Neovisna reprodukcija.** Pronađi jednu osobu koja izvrši `reproduce.sh` na svom računaru i potpiše izjavu. To je jeftino i najjači pojedinačni dokaz.
2. **Uskladi verzije i brojke.** Jedan tag, jedan broj testova, jedan format projekta/računa, i da svi dokumenti upućuju na isti DOI i tag. Sada su v1.9.1, v2.0, v2.1 i v2.1.1 pomiješani.
3. **Riješi oracle problem kroz unaprijed registrirani v0.3.** 5 od 11 grešaka u stress_v3 su regex wording ("nije dostupan", "neću"). To je tvoj oracle, ne model. Objavi v0.3 kao prethodno registriranu promjenu i primijeni ga samo na novi split. Stvarni rezultat modela je onda vjerojatno oko 94%, ali to nemoj tvrditi dok nije ponovljeno na svježim podacima.
4. **Novi split od 150+ zadataka koji nije generiran istim sistemom.** Bar dio mora napisati ili pregledati čovjek (BHS govornik), posebno ijekavica i odluke. Time rješavaš i problem "sam sebi sudac" i problem subjektivnih labela.
5. **Isključi najlakše napade na kredibilitet:** pojasni da je ključ efemeran i da je attestation poslije posla, pa dodaj kratki threat model (šta verifier dokazuje, a šta ne). Zatim pokreni jedan test na modelu drugačije porodice (barem jedna dodatna usporedba), da rezultat ne ovisi o jednom modelu.

## Odluka
- **Ovaj tjedan:** potvrdi rokove, uskladi verzije, pošalji zahtjev za neovisnu reprodukciju. NLnet preskoči ako nemaš tekst spreman, ili pošalji samo ako već imaš budžet i podnosioca riješene.
- **Do 15.1.:** LF SCITT prijava, uz odgovor na mail ako stigne.
- **HUDERIA nota:** odgodi za 4–8 sedmica, dok nema bar stakeholder razgovora i jedne reprodukcije.
- **Horizon/CL4:** ne sada. Prvo nađi partnera.

Napomena: stavke o NLnet budžetu, o tome kako Turing Institute razvija HUDERIA i o formatu poziva su moje opće znanje, ne dio tvojih dokumenata. Provjeri ih na službenim stranicama prije nego što ih upotrijebiš.
