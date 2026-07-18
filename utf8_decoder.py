# the most basic bitstream to utf-8 decoder ever :D
#
# PUBLIC DOMAIN CODE: FEEL FREE TO USE ANYWHERE!!
#
# author: anthony c. bartman (@rommix0)
# date:   7/18/2026

class utf8_decoder:
    '''
    
    bitstream to utf-8 decoder
    
    '''
    def __init__(self, strict=False):
        '''
        
        this should be set to signed int for C++ to cover 32-bits plus -1 as "not ready" flag
        we can get away with signed since UTF-8 only goes up to 21-bits

        strict      -> determine if decoder raises an error if invalid utf-8 byte shows up.
                       it is turned off by default, and treats that byte as a normal 7-bit ASCII byte.
        
        '''
        self.strict = strict
        self.ready  = False
        self.output = 0
        self.count  = 0
    def _ascii(self, x):
        '''
        
        convert byte to 7-bit ASCII byte
        
        '''
        return x & 0x7F
    def __call__(self, x):
        '''
        
        main operations happen here
        
        x   ->   8-bit unsigned integer byte
        
        '''
        if self.count == 0:
            # work with UTF-8 flags here
            if x & 0xF8 == 0xF0:
                # max bits: 17-21
                self.output = x & 0x7
                self.count = 3
            elif x & 0xF0 == 0xE0:
                # max bits: 12-16
                self.output = x & 0xF
                self.count = 2
            elif x & 0xE0 == 0xC0:
                # max bits: 8-11
                self.output = x & 0x1F
                self.count = 1
            else:
                # process like 7-bit ASCII byte
                self.output = self._ascii(x)
                self.ready = True
        elif x & 0xC0 == 0x80:
            # continuation byte
            self.output = (self.output << 6) | (x & 0x3F)
            self.count -= 1
            if self.count == 0:
                self.ready = True
        elif self.strict:
            # raise error when strict is turned on
            raise Exception('invalid utf-8 detected!')
        else:
            # output 7-bit ASCII character as fallback
            self.output = self._ascii(x)
            self.ready  = True

        # output result when ready
        # otherwise, output -1 to indicate "not ready"
        if self.ready:
            self.ready = False
            return self.output
        return -1

if __name__ == '__main__':
    from struct import unpack
    decoder = utf8_decoder(strict=True)
    with open('utf8_demo.txt', 'rb') as f:
        while True:
            b = f.read(1)
            if len(b) == 0: break
            xx = decoder(unpack('>B', b)[0])
            if xx >= 0:
                print(chr(xx), end='')
