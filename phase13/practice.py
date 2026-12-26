"""GPU practice on pages seen before: can Patram point to the sentence that says what to do, and to whom the notice speaks? Usage: practice.py OUT PART PARTS FOLDER. Every answer is only a pointer: engine/first.py shows the printed sentence it matches, or nothing."""
import json, pathlib, sys, time
R = pathlib.Path(__file__).resolve().parent.parent; sys.path[:0] = [str(R / "app"), str(R / "engine")]
Q = {"do": "What does this notice ask its readers to do? Copy the one sentence that says it, exactly as printed. If the notice only informs and asks nothing, answer: Nothing.",
     "news": "Which one sentence of this notice tells its main news or decision? Copy that sentence exactly as printed.",
     "who": "Who is this notice for? Copy only the printed words that name them. If the notice does not say, answer: Not stated.",
     "json": 'Read this notice. Reply with this JSON only: {"for": "", "main_sentence": "", "to_do": ""}. "for": the printed words that name the people the notice is for. "main_sentence": the one printed sentence that tells the main news or decision. "to_do": the one printed sentence that tells the readers what they must do. Copy exactly as printed, never in your own words. Leave a field empty when the notice does not say it.'}
def main(out, part, parts, folder):
    import reader
    M = reader.Patram(); D = {}; F = sorted(pathlib.Path(folder).glob("[xzrq][0-9][0-9].jpg")); F = [f for f in F if f.stem != "x03"][int(part)::int(parts)]; print(len(F), "pages", flush=True)
    for f in F:
        im = reader.open_pages(f.read_bytes())[0]; D[f.stem] = {}
        for k, q in Q.items():
            t = time.time()
            try: a = M._run(im, q, 300)[0]
            except Exception as e: a = f"FAILED {type(e).__name__}"
            D[f.stem][k] = {"a": a, "s": round(time.time() - t, 1)}
        pathlib.Path(out).write_text(json.dumps(D, ensure_ascii=False), encoding="utf-8"); print(f.stem, {k: v["s"] for k, v in D[f.stem].items()}, flush=True)
    print("PRACTICE DONE", flush=True)
if __name__ == "__main__": main(*sys.argv[1:5])
