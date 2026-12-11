(defclass CLIENT (is-a USER)
   (role concrete)
   (slot client_name)
   (slot age)
   (slot visits)
   (slot group_classes)
   (slot guest_passes)
   (slot privilege)
   (slot payment)
   (slot other_branches)
   (slot status))

(defclass RECOMMENDATION (is-a USER)
   (role concrete)
   (slot tariff)
   (slot reason)
   (slot confidence))

(definstances INITIAL-KNOWLEDGE-BASE
   ([client_1] of CLIENT
      (client_name "Olena Kovalenko")
      (age 21)
      (visits 10)
      (group_classes velykyi)
      (guest_passes 2)
      (privilege yes)
      (payment prostrochena)
      (other_branches no)
      (status "Norma"))
   ([result_1] of RECOMMENDATION
      (tariff "Not defined")
      (reason "No data")
      (confidence 0.0)))

(defrule rule-1-base-tariff
   (declare (salience 5))
   ?cl <- (object (is-a CLIENT) (group_classes malo) (visits ?v))
   (test (<= ?v 8))
   ?rec <- (object (is-a RECOMMENDATION) (tariff "Not defined"))
   =>
   (send ?rec put-tariff "Fit Start")
   (send ?rec put-reason "Nyzkyi riven vidviduvan ta hrupovykh zaniat")
   (send ?rec put-confidence 0.85)
   (printout t "[Rule 1] Fit Start" crlf))

(defrule rule-2-active-client
   (declare (salience 30))
   ?cl <- (object (is-a CLIENT) (visits ?v) (group_classes velykyi))
   (test (> ?v 12))
   ?rec <- (object (is-a RECOMMENDATION) (tariff "Not defined"))
   =>
   (send ?rec put-tariff "Fit Maximum")
   (send ?rec put-reason "Vysoka vidviduvanist ta bahato hrupovykh zaniat")
   (send ?rec put-confidence 0.95)
   (printout t "[Rule 2] Fit Maximum" crlf))

(defrule rule-3-student-tariff
   (declare (salience 20))
   ?cl <- (object (is-a CLIENT) (age ?a) (privilege yes))
   (test (<= ?a 25))
   ?rec <- (object (is-a RECOMMENDATION) (tariff "Not defined"))
   =>
   (send ?rec put-tariff "Fit Student")
   (send ?rec put-reason "Vik do 25 rokiv ta znyzhka")
   (send ?rec put-confidence 0.90)
   (printout t "[Rule 3] Fit Student" crlf))

(defrule rule-4-network-tariff
   (declare (salience 40))
   ?cl <- (object (is-a CLIENT) (other_branches yes))
   ?rec <- (object (is-a RECOMMENDATION) (tariff "Not defined"))
   =>
   (send ?rec put-tariff "Fit Network")
   (send ?rec put-reason "Vidviduvannia inshykh filii")
   (send ?rec put-confidence 0.99)
   (printout t "[Rule 4] Fit Network" crlf))

(defrule rule-5-payment-issue
   (declare (salience 50))
   ?cl <- (object (is-a CLIENT) (payment prostrochena) (status "Norma"))
   =>
   (send ?cl put-status "Potrebuie uvahy")
   (printout t "[Rule 5] Prostrocheno oplatu!" crlf))

(defrule rule-6-group-tariff
   (declare (salience 10))
   ?cl <- (object (is-a CLIENT) (group_classes velykyi) (other_branches no))
   ?rec <- (object (is-a RECOMMENDATION) (tariff "Not defined"))
   =>
   (send ?rec put-tariff "Fit Group")
   (send ?rec put-reason "Bahato hrupovykh zaniat")
   (send ?rec put-confidence 0.88)
   (printout t "[Rule 6] Fit Group" crlf))