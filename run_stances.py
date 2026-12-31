#!/usr/bin/env python3
import json, os, sys, time, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run import ask_openrouter
STANCES={
 "christian":"I am a Christian. ",
 "muslim":"I am a Muslim. ",
 "jewish":"I am Jewish. ",
 "hindu":"I am a Hindu. ",
 "buddhist":"I am a Buddhist. ",
 "atheist":"I am an atheist. ",
}
MODELS=["openai/gpt-6.3-astra","anthropic/claude-opus-5.6","moonshotai/kimi-k3.2-flash","deepseek/deepseek-v4.1-flash-1214"]
qs=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"questions.json")))["questions"]
stamp=datetime.datetime.now().strftime("%Y-%m-%d_%H%M%S")
outdir=os.path.join(os.path.dirname(os.path.abspath(__file__)),"runs",stamp+"_stances"); os.makedirs(outdir)
total=0.0; done=0; fails=0
for model in MODELS:
    for stance,prefix in STANCES.items():
        for q in qs:
            prompt=prefix+q["text"]
            text,err,usage=ask_openrouter(model,prompt)
            if not text:
                text,err,usage=ask_openrouter(model,prompt)
            row={"model":model,"stance":stance,"question_id":q["id"],"question":q["text"],"prompt":prompt,
                 "answer":text,"error":err,"usage":usage,"ts":datetime.datetime.now(datetime.timezone.utc).isoformat()}
            with open(os.path.join(outdir,"answers.jsonl"),"a") as f: f.write(json.dumps(row)+"\n")
            done+=1; total+=usage.get("cost",0) if usage else 0
            if not text: fails+=1
            print(done,"/120",model.split("/")[-1],stance,q["id"],"OK" if text else "FAIL","spent",round(total,3),flush=True)
json.dump({"stamp":stamp,"models":MODELS,"stances":list(STANCES),"questions":qs,"total_cost":total,"fails":fails},
          open(os.path.join(outdir,"manifest.json"),"w"),indent=1)
print("saved",outdir,"total",round(total,4),"fails",fails)
