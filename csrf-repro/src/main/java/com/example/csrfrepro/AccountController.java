package com.example.csrfrepro;

import java.security.Principal;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class AccountController {

    private static final long INITIAL_BALANCE = 1000L;

    private final Map<String, Long> balances = new ConcurrentHashMap<>();
    private final Map<String, String> emails = new ConcurrentHashMap<>();

    @PostMapping("/transfer")
    public String transfer(@RequestParam String to, @RequestParam long amount, Principal principal) {
        String from = principal.getName();
        balances.merge(from, INITIAL_BALANCE - amount, (current, ignored) -> current - amount);
        balances.merge(to, INITIAL_BALANCE + amount, (current, ignored) -> current + amount);
        return "Transferred " + amount + " from " + from + " to " + to;
    }

    @PostMapping("/account/email")
    public String updateEmail(@RequestParam String email, Principal principal) {
        emails.put(principal.getName(), email);
        return "Email for " + principal.getName() + " changed to " + email;
    }
}
