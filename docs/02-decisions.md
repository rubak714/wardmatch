# 🧠 Decisions and their price

> [!NOTE]
> Claude proposed and made these decisions while building. I have not reviewed them yet. When I have, I
> write under each one whether I agree.

## 1. The model reads, it never chooses

**The question:** should a language model pick the article from a list of candidates?

**Decision:** no. It may only report what the line says. Plain code compares the details.

**Why:** "18G" and "20G" look almost the same to a model and to an embedding. For a comparison there is a
right answer, and code gives it every time, in the same way, and can show why.

**The price:** every kind of product needs a list of details that matter. A new product is work.

**Reconsider if:** the catalogue has thousands of kinds of products. Then the model could propose the list,
and a person would check it once per product.

*My review: open.*

## 2. Rules first, the agent only for the rest

**The question:** why not send every line to the model?

**Decision:** the rules read first. The agent gets a line only if something is missing.

**Why:** the rules are instant, and they do not have bad days. The agent needs seconds, and it did invent
details during the first trials ([debug log](04-debug-log.md)).

**What the exam said:** the agent solved four more lines and got two more wrong. So a match that it has read
is never shown as ready. It goes to a person, with the proof next to it.

**The price:** two ways to maintain. And the rules can be wrong too, one wrong article came from them.

**Reconsider if:** a model is fast and reliable enough to read everything twice, and both readings agree.

*My review: open.*

## 3. No proof, no detail

**The question:** how to notice that a model has made something up?

**Decision:** four checks. It can only write values that exist in the catalogue. Every detail needs the
exact words from the line, and those words cannot prove a second detail. A number must stand in the line. The
product needs a word from the line too, and a word that fits several products, like "Katheter", is no proof.

**Why:** the checks need no second model, and each one answers a real mistake. They do not catch everything:
a word that the catalogue does not know, like a typing error, is accepted as the name of a product.

**The price:** lines with a real conversion, like "4x4 inch", go to a person although a model could often
solve them. So does "Katheter Ch 16 silikon", which the model understood without the last check.

**Reconsider if:** many lines use other units. Then code should convert them, not the model.

*My review: open.*
