import google.generativeai as genai
import json
import os
import dotenv
import json
from typing import List, Dict


dotenv.load_dotenv()
GOOGLE_API_KEY = os.environ.get('GOOGLE_API_KEY')


def call_gemini_segmentation(input_text, prompt_filename: str = "segmentation_prompt.txt") -> List[Dict]:
    # read prompt
    current_dir = os.path.dirname(os.path.abspath(__file__))
    prompt_path = os.path.join(current_dir, prompt_filename)
    with open(prompt_path, "r", encoding="utf-8") as f:
        prompt = f.read().strip()
    
    full_prompt = prompt + "\n\n" + input_text

    genai.configure(api_key=GOOGLE_API_KEY)
    model = genai.GenerativeModel(model_name="models/gemini-2.0-flash")
    response = model.generate_content(full_prompt, generation_config=genai.types.GenerationConfig(temperature=0))
    raw_text = response.text.strip()

    # remove markdown code block
    if raw_text.startswith("```json"):
        raw_text = raw_text.removeprefix("```json").strip()
    if raw_text.startswith("```"):
        raw_text = raw_text.removeprefix("```").strip()
    if raw_text.endswith("```"):
        raw_text = raw_text.removesuffix("```").strip()

    try:
        response_json = json.loads(raw_text)
        # print(response_json)
        return response_json
    except json.JSONDecodeError as e:
        raise ValueError("Reply is not a valid JSON format\n" + raw_text) from e


def save_dict_to_json(data: list, filename: str) -> None:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(BASE_DIR, f"results/{filename}.json")
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def extract_jokes(segmentation_data: List[Dict], comedian: str = "") -> List[Dict[str, str]]:
    result = []

    for chunk in segmentation_data:
        chunk_name = chunk.get("chunk", "")
        for bit in chunk.get("bits", []):
            bit_name = bit.get("bit", "")
            for joke in bit.get("jokes", []):
                setup = joke.get("setup") or ""
                punchline = joke.get("punchline") or ""
                start_time = joke.get("start_time") or ""
                end_time = joke.get("end_time") or ""

                full_text = setup.strip() + " " + punchline.strip()
                result.append({
                    "text": full_text.strip(),
                    "bit": bit_name,
                    "comedian": comedian,
                    "setup": setup,
                    "punchline": punchline,
                    "start_time": start_time,
                    "end_time": end_time,
                    "chunk": chunk_name
                })

    return result

def laugh_statistics(raw_text, segmentation_data):
    for chunk in segmentation_data:
        for bit in chunk.get("bits", []):
            for joke in bit.get("jokes", []):
                start_time  = joke.get("start_time", -1)
                end_time  = joke.get("end_time", -1)
                
    return



if __name__ == "__main__":
    test_input = '''[0.03 - 1.17] [Comedian] Like, I'm from South Philly.
    [1.55 - 2.58] [Comedian] Uh, I'm from South Philly.
    [2.60 - 3.12] [Comedian] You know what I hate?
    [3.40 - 6.78] [Comedian] I hate the fact that when I say that now, no one gives a shit anymore.
    [6.86 - 11.03] [Comedian] Back in the day, you say you from South Philly, people would be like, oh, he's from South Philly, Hajiwala.
    [11.07 - 12.37] [Comedian] Hajiwala.
    [12.39 - 13.29] [Comedian] This guy's dangerous.
    [13.33 - 15.27] [Comedian] Now you say it, it's like, oh, oh, South Philly's a nice place.
    [16.34 - 19.02] [Comedian] On the gentrification, due to gentrification, it's nice now.
    [19.34 - 22.34] [Comedian] And some of y'all are like, oh, he's about to complain about people moving it.
    [22.56 - 22.86] [Comedian] I'm not.
    [22.88 - 23.52] [Comedian] I don't care that much.
    [23.55 - 24.57] [Comedian] My dad owns this house.
    [24.59 - 25.29] [Comedian] So I don't care.
    [25.31 - 26.09] [Comedian] Uh...
    [26.78 - 28.34] [Comedian] That sounds so selfish, but it's the truth.
    [28.52 - 32.40] [Comedian] All right, now, the thing is, with justification, I'm not angry at people moving in.
    [32.46 - 35.43] [Comedian] I'm angry that it's going to ruin the stories for my kids.
    [35.79 - 39.57] [Comedian] Like, I don't want to be talking to my kids, be walking down the street, and I'm like, yo, see that house right there?
    [40.47 - 41.23] [Comedian] Crack all day.
    [41.25 - 42.23] [Comedian] That's where they sell crack at.
    [42.27 - 43.26] [Comedian] Next to the muffin stand?
    [43.32 - 44.66] [Comedian] It wasn't a muffin stand!
    [46.38 - 48.90] [Comedian] It was crack.
    [48.92 - 50.82] [Comedian] They give me two chocolate chip muffins.
    [52.33 - 53.43] [Comedian] These kids got to learn.
    [55.11 - 60.56] [Comedian] Thing is, a lot of people say in the hood, well, people say that you gotta vote so you can change everything in the hood, make it better.
    [60.88 - 63.08] [Comedian] It's dumb, you know what I mean?
    [63.10 - 67.16] [Comedian] No president should be tweeting.
    [67.18 - 67.34] [Comedian] None.
    [68.10 - 69.77] [Comedian] But his tweets.
    [69.79 - 73.57] [Comedian] He tweets at North Korea like he been beefing with them for like five years and they live around the corner.
    [73.93 - 76.97] [Comedian] Those same tweets, if you work at Applebee's, you're like, I'm gonna leave this one in the drafts.
    [76.99 - 82.38] [Comedian] Like, that might lose my job, you know what I mean?
    [82.40 - 84.02] [Comedian] He's like, no, fuck that, I'm the president.
    [85.60 - 86.61] [Comedian] He sends out tweets.
    [87.03 - 90.21] [Comedian] North Korea, if I see you, I'm going to slap the shit out you.
    [91.23 - 93.71] [Comedian] Swear to God, hashtag free smoke.
    [93.73 - 95.80] [Comedian] You're the president.
    [96.04 - 97.34] [Comedian] You can't use free smoke.
    [97.40 - 98.16] [Comedian] You can't use it.
    [98.82 - 101.46] [Comedian] I'm not going to be surprised tonight if we go to bed and wake up and just eat a dick.
    [101.48 - 101.98] [Comedian] That's what he tweets.
    [102.00 - 103.59] [Comedian] That's the whole tweet.
    [103.61 - 104.33] [Comedian] No context.
    [104.35 - 106.33] [Comedian] It's everybody.
    [106.58 - 108.30] [Comedian] The president doesn't give a fuck, dude.
    [108.32 - 109.06] [Comedian] It's awful.
    [109.56 - 112.99] [Comedian] I see, okay, let's just say, you become a great-grandparent, right?
    [113.09 - 114.81] [Comedian] One day, you're with your grandchild.
    [115.19 - 117.17] [Comedian] You're helping them with their homework, their history homework.
    [117.91 - 126.46] [Comedian] You get to number three, and number three reads, what was the tweet that started the war?
    [128.52 - 130.08] [Comedian] And who was the president that tweeted?
    [130.10 - 134.97] [Comedian] You're gonna be like, eh, that guy made some good points that last time.
    [135.40 - 137.56] [Comedian] It's just what it is, man.
    [137.59 - 138.19] [Comedian] You know what's funny?
    [138.29 - 143.85] [Comedian] Like, I look at this day and age now, and everybody's, like, running around, getting your 23andMe done.
    [145.19 - 145.96] [Comedian] You know what I mean?
    [145.98 - 146.68] [Comedian] Your DNA test.
    [146.70 - 149.62] [Comedian] If you don't know what that is, they send you a DNA test.
    [150.12 - 152.91] [Comedian] You send your DNA back, and you just trust it.
    [154.01 - 154.35] [Comedian] That's it.
    [154.37 - 154.97] [Comedian] You just trust it.
    [154.99 - 156.07] [Comedian] They send you back a piece of paper.
    [156.09 - 156.47] [Comedian] That's what you do.
    [156.49 - 157.71] [Comedian] You give them your DNA.
    [157.73 - 158.67] [Comedian] They give you back some paper.
    [159.81 - 163.08] [Comedian] I mean, you still hide your Social Security number, because that's important to you.
    [163.10 - 164.92] [Comedian] Sometimes when you're social, you get real quiet.
    [165.79 - 168.34] [Comedian] Bunch of DNA.
    [168.36 - 170.04] [Comedian] I'll send it to some random dude I never met.
    [170.06 - 172.18] [Comedian] That makes fucking sense.
    [172.20 - 172.60] [Comedian] I'm sorry.
    [172.68 - 174.79] [Comedian] Maybe it's because I grew up poor.
    [175.05 - 176.03] [Comedian] I just don't trust that shit.
    [176.07 - 176.63] [Comedian] No, hell no.
    [176.65 - 179.21] [Comedian] I'm not sending my DNA to some random person.
    [179.53 - 180.47] [Comedian] Oh, it's a 23 in me.
    [180.66 - 181.42] [Comedian] People get all excited.
    [181.44 - 182.60] [Comedian] They get their little paperback.
    [183.00 - 183.90] [Comedian] You know what I mean?
    [187.40 - 187.76] [Comedian] They start crying.
    [187.78 - 189.51] [Comedian] Oh, I thought I was all Scottish.
    [191.46 - 194.67] [Comedian] Come to find out I'm half Jamaican.
    [194.69 - 195.45] [Comedian] No, the fuck you're not.
    [195.47 - 197.67] [Comedian] You're not half Jamaican.
    [197.69 - 200.88] [Comedian] Whoever stood it off the pages, they just letting them shit, they just making them rain.
    [200.90 - 202.54] [Comedian] They don't give a fuck what envelope they going in.
    [203.22 - 204.02] [Comedian] Think they really care?
    [204.06 - 205.00] [Comedian] They just got a job.
    [205.16 - 206.18] [Comedian] I just got hired, fuck them.
    [206.20 - 208.57] [Comedian] He's Jamaican, you know what I mean?
    [208.59 - 212.29] [Comedian] White dudes in Brooklyn just saying, hey, wagwan, what the fuck is wrong with you, Jeff?
    [213.00 - 213.72] [Comedian] What are you doing?
    [215.12 - 218.14] [Comedian] Get off the back of your leg before you get the shits left on you.
    [218.50 - 220.30] [Comedian] Nah, brethren, check out the paperwork.
    [222.06 - 222.84] [Comedian] You know what's funny?
    [222.92 - 228.19] [Comedian] If the ancestry people, when the 23andMe people get together, they are cloning all you motherfuckers.
    [228.64 - 230.02] [Comedian] When I say that joke, people get a little tight.
    [230.04 - 232.06] [Comedian] They're like, oh, man, fuck, he got a good point.
    [232.10 - 233.47] [Comedian] I did register for both of those.
    [234.02 - 235.10] [Comedian] I'm fucked.
    [235.12 - 236.96] [Comedian] And some people are like, he's just being dramatic.
    [236.98 - 243.59] [Comedian] You say that until you end up at one of those big box buildings or a convenience store, and you're serving you.
    [243.83 - 245.57] [Comedian] You go, oh, this is weird.
    [246.17 - 246.69] [Comedian] Hi, me.
    [246.77 - 247.75] [Comedian] Yeah, motherfucker.
    [247.81 - 248.97] [Comedian] Yeah, they cloned the shit out of you.
    [249.00 - 249.98] [Comedian] You did the hand surgery, didn't you?
    [250.02 - 250.80] [Comedian] Yep, they got me good.
    [252.44 - 255.20] [Comedian] All 23andMe is is like Carfax with DNA.
    [255.88 - 258.04] [Comedian] It just shows you all this shit that could be, you know what I mean?
    [258.54 - 260.31] [Comedian] And if you had a previous owner, that's for black people.
    [260.33 - 261.65] [Comedian] That's that.'''

    output = call_gemini_segmentation(test_input)
    res = extract_jokes(output)
    for i in res[:3]:
        print(i)
    save_dict_to_json(output, "test_segmentaion_2")