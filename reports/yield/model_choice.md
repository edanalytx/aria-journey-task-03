# Which model and why

I chose **V2**, the linear regression that also knows the square of the rain.

In 5-fold cross-validation on the training plots, V1 was wrong by 2.35 quintals per acre on average and V2 by 1.06. V1 can only say "more rain is better" or "more rain is worse". With the square, the line for rain can go up and then down, so a dry season and a flooded field are both bad.

On the plots of 2025 the simple rule is wrong by 4.08 quintals per acre and V2 by 1.17. The model is 2.91 quintals per acre closer than the rule.

I used the plots of 2025 one time, after the choice was final.
