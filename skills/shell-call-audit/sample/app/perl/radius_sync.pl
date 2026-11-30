#!/usr/bin/perl
# Synchronizacja abonentów ISP z serwerem RADIUS.
use strict;
use warnings;

my %conf = (radclient => '/usr/bin/radclient', nas => 'nas1.example', secret_file => '/etc/isp/radius.secret');

sub disconnect_user {
    my ($login) = @_;
    my $out = `echo "User-Name=$login" | $conf{radclient} $conf{nas} disconnect`;
    return $out;
}

sub restart_service {
    system('/usr/sbin/service', 'freeradius', 'reload') == 0
        or warn "reload failed: $?";
}

1;
