import os
import openai
from dotenv import load_dotenv

load_dotenv()

"""
Before submitting the assignment, describe here in a few sentences what you would have built next if you spent 2 more hours on this project:

If I had 2 more hours on this project, I would implement story categorization to generate different types of stories based on the user's input like adventures or fairytales.
"""

def call_model(prompt: str, max_tokens=3000, temperature=0.1) -> str:
    openai.api_key = os.getenv("OPENAI_API_KEY") # please use your own openai api key here.
    resp = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}],
        stream=False,
        max_tokens=max_tokens,
        temperature=temperature,
    )
    return resp.choices[0].message["content"]  # type: ignore

def revise_story(original_story: str, judge_feedback: str) -> str:
    prompt = f"""
    You are a children's story editor. Please improve this bedtime story for ages 5-10 based on the feedback given. 

    ORIGINAL STORY:
    {original_story}

    FEEDBACK TO INCORPORATE:
    {judge_feedback}

    Revise the story by:
    - Keeping the same plot and characters
    - Incorporating the feedback to improve quality
    - Maintaining the same structure (2-3 paragraphs + 3 choices)
    - Making it more engaging and age-appropriate based on the suggestions
    - Don't continue the story beyond the three choices
    - Don't have the character make the choice, that should be for the user to decide

    Format the choices as:
    1. [First option]
    2. [Second option] 
    3. [Third option]
    """
    
    return call_model(prompt)

def continue_story(previous_story: str, choice_input: str, judge_feedback: str) -> str:
    
    selected_choice = ""
    if choice_input:
        selected_choice = f"CHOICE SELECTION: The user chose Choice {choice_input}"

    feedback = ""
    if judge_feedback:
        feedback = f"FEEDBACK: Incorporate these suggestions into the story: {judge_feedback}"
    
    prompt = f"""
    Continue this interactive bedtime story for ages 5-10. 

    PREVIOUS STORY:
    {previous_story}

    WHAT HAPPENED: {selected_choice}
    {feedback}

    Continue the story by:
    - Writing what happens next based on the choice made (2-3 paragraphs)
    - Advancing the plot meaningfully
    - Provide 3 new choices for what happens next
    - Ensure that the story ends after user has chosen 3 choices

    Keep it engaging, age-appropriate, and maintain the story's tone and characters.
    """
    
    return call_model(prompt)

def end_story(previous_story: str, choice_input: str) -> str:
    
    selected_choice = "The character chose Choice " + choice_input
    
    prompt = f"""
    End this interactive bedtime story for ages 5-10. 

    PREVIOUS STORY:
    {previous_story}

    FINAL CHOICE: {selected_choice}

    - Writing a satisfying ending based on the final choice made (2-3 paragraphs)
    - Resolving all plot threads
    - Including a gentle moral lesson if appropriate
    - Making it a heartwarming and positive conclusion suitable for bedtime

    Since this is the final ending, do not add any more changes please.

    Keep it engaging, age-appropriate, and maintain the story's tone and characters.
    """
    
    return call_model(prompt)

def generate_eval_template(story: str, max_tokens=3000, temperature=0.1) -> str:

    prompt = f"""
    You are a STRICT children's story quality judge. Evaluate this story segment for ages 5-10, be critical and thorough:
    
    Evaluate this complete bedtime story for quality:
    
    {story}
    
    Please assess:
    1. Age appropriateness (5-10 years old)
    2. Narrative flow and engagement
    3. Character development
    4. Story structure and pacing
    5. Overall quality and entertainment value
    
    Provide a overall rating out of 10 and specific feedback for improvement.
    """

    try:
        resp = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}],
        stream=False,
        max_tokens=max_tokens,
        temperature=temperature,
        )

        return resp.choices[0].message["content"]
    except Exception as e:
        return("Error: ", str(e))
    
# example_requests = "A story about a girl named Alice and her best friend Bob, who happens to be a cat."

def main():
    user_input = input("What kind of adventure story do you want to hear? ")

    initial_prompt = f"""
    Create an engaging bedtime story for ages 5-10 based on this request: {user_input}

    Requirements:
    - Age-appropriate content (no violence, mild challenges only)
    - Interesting characters children can relate to
    - Clear, simple language
    - 2-3 paragraphs to set up the story
    - Add a breakline between the story and the three choices for better visuals
    - End with exactly 3 choices for what happens next
    - Ensure that the story ends after user has chosen 3 choices
    
    Format the choices as:
    1. [First option]
    2. [Second option] 
    3. [Third option]
    """

    current_story = call_model(initial_prompt)
    # print(current_story)
    improved = generate_eval_template(current_story)
    # print("\nAFTER REVISION\n")
    # print(improved)
    current_story = revise_story(current_story, improved)
    complete_story = current_story
    print("\nSTART OF STORY \n")
    print(current_story)

    for choice_round in range(3):
        choice_input = input(f"\nCHOICE {choice_round + 1}/3 - What should happen next? Choose 1, 2, or 3: \n").strip()

        if choice_input not in ["1", "2", "3"]:
            print("Invalid choice. Defaulting to choice 1.")
            choice_input = "1"

        if choice_round < 2:
            continued = continue_story(current_story, choice_input, judge_feedback="")
            # print("\nBEFORE REVISION\n")
            # print(continued)
            improved = generate_eval_template(continued)
            # print("\nAI FEEDBACK\n")
            # print(improved)
            continued = revise_story(continued, improved)
            current_story = continued  # update current
            complete_story += "\n\n" + continued  # add to complete
            
            print("\nSTORY CONTINUES \n")
            print(continued)
            
        else:  # final choice
            ending = end_story(current_story, choice_input)
            complete_story += "\n\n" + ending

            print("\nSTORY ENDING \n")
            print(ending)

    # print(generate_eval_template(complete_story))

if __name__ == "__main__":
    main()