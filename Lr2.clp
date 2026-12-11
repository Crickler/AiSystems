(deffunction ask-question (?question $?allowed-values)

   (printout t ?question)
   (bind ?answer (read))

   (if (lexemep ?answer)
       then
       (bind ?answer (lowcase ?answer)))

   (while (not (member$ ?answer ?allowed-values)) do

      (printout t "Invalid answer. Please try again." crlf)
      (printout t ?question)
      (bind ?answer (read))

      (if (lexemep ?answer)
          then
          (bind ?answer (lowcase ?answer)))
   )

   ?answer
)

(deffunction role-of (?answer)

   (if (eq ?answer f)
       then filmmaker
       else
       (if (eq ?answer p)
           then publisher
           else
           (if (eq ?answer c)
               then podcaster
               else photographer)))
)

(deffunction budget-of (?answer)

   (if (eq ?answer l)
       then 1
       else
       (if (eq ?answer m)
           then 2
           else 3))
)

(deffunction cap-of (?answer)

   (if (eq ?answer w)
       then 1
       else 2)
)

(deffacts initial-facts

   (system-started)

   (role-info filmmaker "Filmmaker" video photo)
   (role-info publisher "Publisher" text photo)
   (role-info podcaster "Podcaster" audio photo)
   (role-info photographer "Photographer" photo text)

   (category-label audio "sound recording and editing")
   (category-label video "video editing")
   (category-label photo "photo editing")
   (category-label text "text and publishing")

   (program audio 0 "Audacity"
      "Free. Simple multitrack recorder and editor. Covers trimming, noise removal and basic effects, enough for voice notes and a first podcast.")
   (program audio 1 "Reaper"
      "Paid. Full digital audio workstation. Unlimited tracks, plug-in support and flexible mixing for regular, serious production.")
   (program audio 2 "Adobe Audition"
      "Paid. Studio-grade audio suite. Spectral repair, advanced noise reduction, mastering and a broadcast-level workflow.")

   (program video 0 "Shotcut or OpenShot"
      "Free. Simple timeline editors. Cutting, basic transitions and titles with Full HD export, light enough for weak PCs.")
   (program video 1 "Wondershare Filmora"
      "Paid. Friendly editor with ready-made effects, templates and transitions. Handles high-resolution footage for regular projects.")
   (program video 2 "DaVinci Resolve Studio"
      "Paid. Professional editor. Color grading, audio mixing, visual effects and multicamera work on high-resolution projects.")

   (program photo 0 "Paint.NET"
      "Free. Lightweight image editor. Cropping, resizing, basic corrections and simple layers.")
   (program photo 1 "Corel PaintShop Pro"
      "Paid. Advanced photo editor. RAW processing, retouching tools, layers and batch processing.")
   (program photo 2 "Adobe Photoshop"
      "Paid. Industry-standard editor. Non-destructive layers, advanced retouching, compositing and professional color management.")

   (program text 0 "AbiWord"
      "Free. Lightweight word processor. Formatting, tables and spell checking for everyday documents.")
   (program text 1 "Microsoft Office"
      "Paid. Complete writing suite. Styles, review and change tracking, templates and cloud sync for larger documents.")
   (program text 2 "Adobe InDesign"
      "Paid. Professional publishing tool. Precise typography, long-document layout and print-ready output.")
)

(defrule ask-role

   (system-started)
   (not (role ?))

   =>

   (printout t crlf)
   (printout t "       SOFTWARE SELECTION EXPERT SYSTEM"             crlf)
   (printout t "==================================================" crlf)
   (printout t crlf)
   (printout t "Choose your role:" crlf)
   (printout t "f - Filmmaker" crlf)
   (printout t "p - Publisher" crlf)
   (printout t "c - Podcaster" crlf)
   (printout t "g - Photographer" crlf)
   (printout t crlf)

   (bind ?answer
      (ask-question "Your choice: " f p c g))

   (assert (role (role-of ?answer)))
)

(defrule ask-budget

   (role ?)
   (not (budget ?))

   =>

   (printout t crlf)
   (printout t "Choose your budget for software:" crlf)
   (printout t "l - low" crlf)
   (printout t "m - medium" crlf)
   (printout t "h - high" crlf)
   (printout t crlf)

   (bind ?answer
      (ask-question "Your choice: " l m h))

   (assert (budget (budget-of ?answer)))
)

(defrule ask-pc

   (budget ?)
   (not (pc-cap ?))

   =>

   (printout t crlf)
   (printout t "Choose your PC:" crlf)
   (printout t "w - weak PC (old or low-end)" crlf)
   (printout t "a - average or stronger PC" crlf)
   (printout t crlf)

   (bind ?answer
      (ask-question "Your choice: " w a))

   (assert (pc-cap (cap-of ?answer)))
)

(defrule choose-main

   (role ?r)
   (role-info ?r ? ?cat ?)
   (budget ?b)
   (pc-cap ?cap)

   (program ?cat ?cost&:(and (<= ?cost ?b) (<= ?cost ?cap)) ?name ?desc)

   (not (program ?cat ?c2&:(and (> ?c2 ?cost) (<= ?c2 ?b) (<= ?c2 ?cap)) ? ?))

   (not (main ? ? ?))

   =>

   (assert (main ?cat ?name ?desc))
   (assert (left (- ?b ?cost)))
)

(defrule choose-second

   (role ?r)
   (role-info ?r ? ? ?cat)
   (left ?l)
   (pc-cap ?cap)

   (program ?cat ?cost&:(and (<= ?cost ?l) (<= ?cost ?cap)) ?name ?desc)

   (not (program ?cat ?c2&:(and (> ?c2 ?cost) (<= ?c2 ?l) (<= ?c2 ?cap)) ? ?))

   (not (second ? ? ?))

   =>

   (assert (second ?cat ?name ?desc))
)

(defrule report

   (role ?r)
   (role-info ?r ?label ? ?)
   (main ?cat1 ?name1 ?desc1)
   (second ?cat2 ?name2 ?desc2)
   (category-label ?cat1 ?label1)
   (category-label ?cat2 ?label2)
   (not (reported))

   =>

   (assert (reported))

   (printout t crlf)
   (printout t crlf)
   (printout t "       RECOMMENDED SOFTWARE"                         crlf)
   (printout t "==================================================" crlf)
   (printout t crlf)
   (printout t "Role: " ?label crlf)
   (printout t crlf)
   (printout t "1. " ?name1 " (" ?label1 ")" crlf)
   (printout t "   " ?desc1 crlf)
   (printout t crlf)
   (printout t "2. " ?name2 " (" ?label2 ")" crlf)
   (printout t "   " ?desc2 crlf)
   (printout t crlf)
)
