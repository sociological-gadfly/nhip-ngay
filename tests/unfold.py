# The redesign folded optional sections away. Tests of what is inside them start with those folds open. “Plan my day” is left out, because opening it starts the questions;
# today_review.py and rooms_review.py check that they are closed for her.
FOLDS="dNext laterW shopBought shopSchedule dPanSuggestions dFoodHistory dMealPlan dRecipes thingS ownS impS dOutPlan dOutHistory dMakeover dWardrobe".split()
UNFOLD="\ndocument.addEventListener('DOMContentLoaded',()=>{for(const i of %r){const e=document.getElementById(i);if(e)e.open=true}});"%FOLDS
